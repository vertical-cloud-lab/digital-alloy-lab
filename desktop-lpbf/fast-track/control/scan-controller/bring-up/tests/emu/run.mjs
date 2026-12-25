#!/usr/bin/env node
// MicroPython-on-RP2040 test harness built on rp2040js (github.com/wokwi/rp2040js, MIT).
//
//   node run.mjs --main main.py [--extra lib.py[=dest/lib.py] ...]
//        [--pins 2,3,4] [--edges out.csv] [--sock 127.0.0.1:0] [--ctrl 127.0.0.1:0]
//        [--max-sim-ms N] [--max-wall-s N] [--speed X] ...
//
// See README.md in this folder. Parts are adapted from rp2040js (MIT; LICENSE-rp2040js.txt).
// What this file adds on top of stock rp2040js 1.4.4:
//  * PIO state machines are clocked from the emulated clock (stock rp2040js steps PIO in a
//    setTimeout loop that is not tied to emulated time and ignores clock dividers and delays).
//  * CPU cycle time follows the modeled clk_sys (stock: fixed 8 ns = 125 MHz).
//  * Pad model: output levels loop back into the input path, pulls are honored, and pins can be
//    driven externally from the control socket. GPIO24 (Pico VBUS sense) is high while attached.
//  * Watchdog / machine.reset(): the chip is rebuilt (flash and watchdog reason kept).
//  * USB CDC host with an unbounded queue, "host stops reading", DTR drop, detach and re-attach.
//  * GPIO edges with emulated timestamps to CSV; serial on TCP (or stdio); JSON control socket.

import fs from 'node:fs';
import net from 'node:net';
import os from 'node:os';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { parseArgs } from 'node:util';
import { fileURLToPath } from 'node:url';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
// Downloads (npm packages, firmware, bootrom, venv) live in EMU_DEPS (default /tmp/emu); scripts may live elsewhere.
const EMU_DIR = process.env.EMU_DEPS || (fs.existsSync(path.join(SCRIPT_DIR, 'dl-npm')) ? SCRIPT_DIR : '/tmp/emu');
const MKLFS = [path.join(SCRIPT_DIR, 'mklfs.py'), path.join(SCRIPT_DIR, 'lib/mklfs.py'), path.join(EMU_DIR, 'lib/mklfs.py')].find((p) => fs.existsSync(p));
const RP = path.join(EMU_DIR, 'dl-npm/node_modules/rp2040js/dist/esm');
const { RP2040, GPIOPinState, FIFO, createSetupPacket, getDescriptorPacket, setDeviceAddressPacket,
  setDeviceConfigurationPacket, DataDirection, SetupType, SetupRecipient, DescriptorType } =
  await import(path.join(RP, 'index.js'));
const { SimulationClock } = await import(path.join(RP, 'clock/simulation-clock.js'));
const { WaitType } = await import(path.join(RP, 'peripherals/pio.js'));

// ---------------------------------------------------------------------------------------------
// Options
// ---------------------------------------------------------------------------------------------
const { values: opt } = parseArgs({
  options: {
    main: { type: 'string' },
    extra: { type: 'string', multiple: true, default: [] },
    'fs-image': { type: 'string' },
    uf2: { type: 'string' },
    pins: { type: 'string' },
    edges: { type: 'string' },
    'edge-detail': { type: 'boolean', default: false },
    'max-edges': { type: 'string', default: '5000000' },
    'exit-on': { type: 'string' },
    sock: { type: 'string', default: '127.0.0.1:0' },
    stdio: { type: 'boolean', default: false },
    ctrl: { type: 'string', default: '127.0.0.1:0' },
    'max-sim-ms': { type: 'string' },
    'max-wall-s': { type: 'string', default: '1800' },
    speed: { type: 'string', default: '0' },
    'no-wait-client': { type: 'boolean', default: false },
    'start-paused': { type: 'boolean', default: false },
    'serial-log': { type: 'string' },
    transcript: { type: 'string' },
    events: { type: 'string' },
    'cpu-clock': { type: 'string', default: 'follow' },
    'no-pad-loopback': { type: 'boolean', default: false },
    vbus: { type: 'string', default: '1' },
    'no-wdt-reset': { type: 'boolean', default: false },
    'fs-offset': { type: 'string', default: '0xa0000' },
    'fs-blocks': { type: 'string', default: '352' },
    'stock-pio': { type: 'boolean', default: false },
    python: { type: 'string', default: path.join(EMU_DIR, 'venv/bin/python') },
    quiet: { type: 'boolean', default: false },
    help: { type: 'boolean', short: 'h', default: false },
  },
  allowPositionals: false,
});

if (opt.help) {
  process.stdout.write(fs.readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\n')
    .filter((l) => l.startsWith('//')).slice(0, 8).map((l) => l.slice(3)).join('\n') + '\n');
  process.exit(0);
}

const log = (...a) => { if (!opt.quiet) process.stderr.write(`[emu] ${a.join(' ')}\n`); };
const emit = (obj) => process.stderr.write(`EMU ${JSON.stringify(obj)}\n`);
const die = (msg) => { process.stderr.write(`[emu] error: ${msg}\n`); process.exit(2); };

function hostPort(s) {
  const i = s.lastIndexOf(':');
  if (i < 0) die(`expected host:port, got ${s}`);
  return { host: s.slice(0, i), port: Number(s.slice(i + 1)) };
}

const FLASH_SIZE = 2 * 1024 * 1024; // Raspberry Pi Pico: 2 MB W25Q16
const FS_OFFSET = Number(opt['fs-offset']);
const FS_BLOCKS = Number(opt['fs-blocks']);
const FS_BLOCK = 4096;

// GPIO / USB constants
const NUM_GPIO = 30;
const VBUS_PIN = 24;
const SIE_SUSPENDED = 1 << 4;
const SIE_STATUS_REG = 0x50;
const EP0_IN_BUFFER_CONTROL = 0x80;
const USB_BUF_CTRL_AVAILABLE = 1 << 10;
const CDC_SET_CONTROL_LINE_STATE = 0x22;
const CDC_DATA_CLASS = 10;
const PIO_CTRL = 0x000;
const SM_SHIFTCTRL_REL = 0x0d0 - 0x0c8; // SMx_SHIFTCTRL relative to SMx_CLKDIV

// ---------------------------------------------------------------------------------------------
// Firmware + filesystem image
// ---------------------------------------------------------------------------------------------
function findDefaultUF2() {
  const dir = path.join(EMU_DIR, 'dl-fw');
  const c = fs.existsSync(dir) ? fs.readdirSync(dir).filter((f) => /^RPI_PICO-.*\.uf2$/.test(f) && !/preview/.test(f)).sort() : [];
  if (!c.length) die(`no --uf2 given and no RPI_PICO-*.uf2 in ${dir}`);
  return path.join(dir, c[c.length - 1]);
}

function loadUF2Into(buf, flash) {
  let blocks = 0, maxEnd = 0;
  for (let off = 0; off + 512 <= buf.length; off += 512) {
    const dv = new DataView(buf.buffer, buf.byteOffset + off, 512);
    if (dv.getUint32(0, true) !== 0x0a324655 || dv.getUint32(4, true) !== 0x9e5d5157 ||
        dv.getUint32(508, true) !== 0x0ab16f30) continue;
    const flags = dv.getUint32(8, true), addr = dv.getUint32(12, true);
    const size = dv.getUint32(16, true), family = dv.getUint32(28, true);
    if (flags & 0x1) continue; // not main flash
    if ((flags & 0x2000) && family !== 0xe48bff56) continue; // other family (e.g. RP2350)
    const o = addr - 0x10000000;
    if (o < 0 || o + size > flash.length) die(`UF2 block outside flash: 0x${addr.toString(16)}`);
    flash.set(buf.subarray(off + 32, off + 32 + size), o);
    blocks++; maxEnd = Math.max(maxEnd, o + size);
  }
  if (!blocks) die('no RP2040 blocks found in UF2');
  return { blocks, maxEnd };
}

function buildFlash() {
  const uf2Path = opt.uf2 ?? findDefaultUF2();
  const flash = new Uint8Array(FLASH_SIZE).fill(0xff);
  const { blocks, maxEnd } = loadUF2Into(fs.readFileSync(uf2Path), flash);
  if (maxEnd > FS_OFFSET) die(`firmware (ends 0x${maxEnd.toString(16)}) overlaps the filesystem at 0x${FS_OFFSET.toString(16)}`);
  let img, files = [];
  if (opt['fs-image']) {
    img = fs.readFileSync(opt['fs-image']);
  } else {
    if (!opt.main) die('--main is required (or --fs-image)');
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'emu-fs-'));
    const out = path.join(tmp, 'fs.img');
    const specs = [`${opt.main}=main.py`, ...opt.extra];
    for (const s of specs) {
      const src = s.split('=')[0];
      if (!fs.existsSync(src)) die(`file not found: ${src}`);
    }
    const res = execFileSync(opt.python, ['-I', MKLFS, '--out', out,
      '--block-size', String(FS_BLOCK), '--block-count', String(FS_BLOCKS), ...specs]);
    files = JSON.parse(res.toString()).files;
    img = fs.readFileSync(out);
    fs.rmSync(tmp, { recursive: true, force: true });
  }
  if (img.length > FS_BLOCKS * FS_BLOCK) die(`filesystem image too large (${img.length} bytes)`);
  flash.set(img, FS_OFFSET);
  return { flash, uf2Path, blocks, files };
}

function loadBootrom() {
  const b = fs.readFileSync(path.join(EMU_DIR, 'lib/bootrom-b1.bin'));
  return new Uint32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length));
}

// ---------------------------------------------------------------------------------------------
// Logger for rp2040js: never throws, prints each distinct warning once
// ---------------------------------------------------------------------------------------------
class HarnessLogger {
  constructor() { this.seen = new Set(); this.count = 0; }
  key(c, m) { return `${c}: ${m.replace(/0x[0-9a-f]+|\d+/gi, '#')}`; }
  debug() {}
  info() {}
  warn(c, m) { this.note('warn', c, m); }
  error(c, m) { this.note('error', c, m); }
  note(level, c, m) {
    this.count++;
    const k = this.key(c, m);
    if (this.seen.has(k)) return;
    this.seen.add(k);
    if (this.seen.size <= 50) log(`rp2040js ${level}: ${c}: ${m}`);
  }
}

// ---------------------------------------------------------------------------------------------
// PIO state machine clocking on the emulated clock
// ---------------------------------------------------------------------------------------------
const PARKABLE = new Set([WaitType.txFIFO, WaitType.rxFIFO, WaitType.Out, WaitType.In]);

class SMClock {
  constructor(chip, pio, m) {
    this.chip = chip; this.clock = chip.clock; this.pio = pio; this.m = m;
    this.alarm = this.clock.createAlarm(() => this.tick());
    this.active = false; this.parked = false;
    this.k = 0; this.epoch = 0; this.div256 = 256; this.cyc = 8;
    this.lastWaiting = false; this.lastCycles = 0;
    this.ticks = 0;
    const origCheckWait = m.checkWait.bind(m);
    m.checkWait = () => {
      const was = m.waiting;
      origCheckWait();
      if (was && !m.waiting && this.parked) this.unpark();
    };
    const origRestart = m.restart.bind(m);
    m.restart = () => { origRestart(); this.onRestart(); };
    m.clkDivRestart = () => { if (this.active) this.rebase(true); };
    // FIFO joining (SHIFTCTRL FJOIN_TX bit 30 / FJOIN_RX bit 31): rp2040js always has 4 + 4 entries
    const origSmWrite = m.writeUint32.bind(m);
    m.writeUint32 = (offset, value) => {
      const before = m.shiftCtrl >>> 30;
      origSmWrite(offset, value);
      const join = m.shiftCtrl >>> 30;
      if (offset === SM_SHIFTCTRL_REL && join !== before) {
        m.txFIFO = new FIFO(join === 1 ? 8 : join === 2 ? 0 : 4);
        m.rxFIFO = new FIFO(join === 2 ? 8 : join === 1 ? 0 : 4);
        m.updateDMATx(); m.updateDMARx(); pio.checkInterrupts();
      }
    };
  }
  divOf() {
    const i = this.m.clockDivInt;
    return i === 0 ? 65536 * 256 : i * 256 + this.m.clockDivFrac;
  }
  timeOf(k) { return this.epoch + Math.floor((k * this.div256) / 256) * this.cyc; }
  kAtOrBefore(t) {
    let k = Math.max(0, Math.floor(((t - this.epoch) / this.cyc) * 256 / this.div256));
    while (this.timeOf(k + 1) <= t) k++;
    while (k > 0 && this.timeOf(k) > t) k--;
    return k;
  }
  schedule(k) {
    this.k = k;
    this.alarm.schedule(Math.max(0, this.timeOf(k) - this.clock.nanos));
  }
  start() {
    this.active = true; this.parked = false;
    this.lastWaiting = this.m.waiting; this.lastCycles = this.m.cycles;
    this.rebase(true);
  }
  stop() { this.active = false; this.parked = false; this.alarm.cancel(); }
  rebase(reschedule) {
    this.epoch = this.clock.nanos; this.k = 0;
    this.div256 = this.divOf();
    this.cyc = 1e9 / this.chip.mcu.clkSys;
    if (reschedule && this.active && !this.parked) this.schedule(1);
  }
  unpark() {
    this.parked = false;
    if (this.active) this.schedule(this.kAtOrBefore(this.clock.nanos) + 1);
  }
  onRestart() {
    this.lastWaiting = false; this.lastCycles = this.m.cycles;
    if (this.active) { this.parked = false; this.schedule(this.kAtOrBefore(this.clock.nanos) + 1); }
  }
  tick() {
    if (!this.active) return;
    const m = this.m, pio = this.pio;
    this.ticks++;
    const d = this.divOf();
    if (d !== this.div256) { this.epoch = this.clock.nanos; this.k = 0; this.div256 = d; }
    let stall = 0;
    if (this.lastWaiting && !m.waiting) {
      // A stalled instruction completed outside our clock edge (FIFO write by the CPU, IRQ,
      // input pin change): this edge is its completion cycle, then its delay cycles follow.
      stall = Math.max(0, m.cycles - this.lastCycles);
    } else if (m.waiting) {
      const c0 = m.cycles;
      m.checkWait();
      if (!m.waiting) stall = Math.max(0, m.cycles - c0);
      pio.checkChangedPins();
    } else {
      const c0 = m.cycles;
      m.step();
      if (!m.waiting) stall = Math.max(0, m.cycles - c0 - 1);
      pio.checkChangedPins();
    }
    this.lastWaiting = m.waiting; this.lastCycles = m.cycles;
    if (m.waiting && PARKABLE.has(m.waitType)) { this.parked = true; return; } // woken by checkWait
    this.schedule(this.k + 1 + stall);
  }
}

function installPIO(chip) {
  const scheds = [];
  for (const pio of chip.mcu.pio) {
    const list = pio.machines.map((m) => new SMClock(chip, pio, m));
    scheds.push(...list);
    const sync = () => {
      for (let i = 0; i < 4; i++) {
        const m = pio.machines[i], s = list[i];
        if (m.enabled && !s.active) s.start();
        else if (!m.enabled && s.active) s.stop();
      }
    };
    pio.run = () => {}; // replaces the stock setTimeout loop
    const origWrite = pio.writeUint32.bind(pio);
    pio.writeUint32 = (offset, value) => {
      origWrite(offset, value);
      if (offset === PIO_CTRL) sync();
      pio.checkChangedPins();
    };
  }
  chip.mcu.addClockListener(() => { for (const s of scheds) if (s.active) s.rebase(true); });
  return scheds;
}

// ---------------------------------------------------------------------------------------------
// USB CDC host (adapted from rp2040js src/usb/cdc.ts, MIT)
// ---------------------------------------------------------------------------------------------
function parseCdcEndpoints(desc) {
  let i = 0, inCdcData = false;
  const r = { in: -1, out: -1, iface: 0 };
  while (i < desc.length) {
    const len = desc[i];
    if (len < 2 || i + len > desc.length) break;
    const type = desc[i + 1];
    if (type === DescriptorType.Interface && len === 9) {
      inCdcData = desc[i + 4] === 2 && desc[i + 5] === CDC_DATA_CLASS;
      if (desc[i + 5] === 2) r.iface = desc[i + 2]; // CDC communications interface
    }
    if (inCdcData && type === DescriptorType.Endpoint && len === 7 && (desc[i + 3] & 3) === 2) {
      if (desc[i + 2] & 0x80) r.in = desc[i + 2] & 0xf; else r.out = desc[i + 2] & 0xf;
    }
    i += len;
  }
  return r;
}

class CdcHost {
  constructor(h, chip, flags) {
    this.h = h; this.chip = chip; this.usb = chip.mcu.usbCtrl;
    this.attached = flags.attached; this.reading = flags.reading;
    this.dtr = flags.dtr; this.rts = flags.rts;
    this.queue = []; this.qbytes = 0;
    this.resetEnum();
    this.deferred = new Set();
    this.suspendAlarm = chip.clock.createAlarm(() => {
      if (!this.attached) { this.usb.sieStatus |= SIE_SUSPENDED; this.usb.sieStatusUpdated(); }
    });
    const usb = this.usb;
    usb.onUSBEnabled = () => { this.enabled = true; if (this.attached) usb.resetDevice(); };
    usb.onResetReceived = () => {
      if (!this.attached) return;
      this.resetEnum();
      this.state = 'set_address';
      usb.sendSetupPacket(setDeviceAddressPacket(1));
    };
    usb.onEndpointWrite = (ep, buf) => this.onIn(ep, buf);
    usb.onEndpointRead = (ep, size) => this.onOutArmed(ep, size);
    // rp2040js gap: SIE_STATUS.SUSPENDED is missing from its write-1-to-clear mask, so firmware could never
    // acknowledge a suspend and the USB interrupt would fire forever. Make it write-clear, as on silicon.
    const origUsbWrite = usb.writeUint32.bind(usb);
    usb.writeUint32 = (offset, value) => {
      origUsbWrite(offset, value);
      if (offset === SIE_STATUS_REG && (usb.rawWriteValue & SIE_SUSPENDED) && (usb.sieStatus & SIE_SUSPENDED)) {
        usb.sieStatus &= ~SIE_SUSPENDED;
        usb.sieStatusUpdated();
      }
    };
    const origDPRAM = usb.DPRAMUpdated.bind(usb);
    this.origDPRAM = origDPRAM;
    usb.DPRAMUpdated = (offset, value) => {
      if ((!this.reading || !this.attached) && this.inEndpoint > 0 &&
          offset === EP0_IN_BUFFER_CONTROL + 8 * this.inEndpoint &&
          ((value & USB_BUF_CTRL_AVAILABLE) || ((value >>> 16) & USB_BUF_CTRL_AVAILABLE))) {
        this.deferred.add(offset); // host is not polling: the IN buffer stays armed (NAK)
        return;
      }
      origDPRAM(offset, value);
    };
  }
  resetEnum() {
    this.state = 'idle';
    this.descriptorsSize = null; this.descriptors = [];
    this.inEndpoint = -1; this.outEndpoint = -1; this.iface = 0;
    this.pendingReadSize = null; this.ctrlQueue = []; this.ctrlBusy = false;
    this.configured = false;
  }
  sendSetup(pkt) { this.ctrlBusy = true; this.usb.sendSetupPacket(pkt); }
  lineStatePacket() {
    return createSetupPacket({
      dataDirection: DataDirection.HostToDevice, type: SetupType.Class,
      recipient: SetupRecipient.Interface,
      bRequest: CDC_SET_CONTROL_LINE_STATE,
      wValue: (this.dtr ? 1 : 0) | (this.rts ? 2 : 0), wIndex: this.iface, wLength: 0,
    });
  }
  onIn(ep, buf) {
    if (!this.attached) return;
    if (ep === 0) {
      if (buf.length === 0) return this.onZLP();
      if (this.state === 'get_config9' && buf.length >= 4 && buf[1] === DescriptorType.Configration) {
        this.descriptorsSize = buf[2] | (buf[3] << 8);
        this.state = 'get_config';
        this.usb.sendSetupPacket(getDescriptorPacket(DescriptorType.Configration, this.descriptorsSize));
        return;
      }
      if (this.state === 'get_config') {
        this.descriptors.push(...buf);
        if (this.descriptors.length >= this.descriptorsSize) {
          const e = parseCdcEndpoints(this.descriptors);
          this.inEndpoint = e.in; this.outEndpoint = e.out; this.iface = e.iface;
          this.state = 'set_config';
          this.usb.sendSetupPacket(setDeviceConfigurationPacket(1));
        }
      }
      return;
    }
    if (ep === this.inEndpoint) this.h.onDeviceSerial(buf);
  }
  onZLP() {
    switch (this.state) {
      case 'set_address':
        this.state = 'get_config9';
        this.usb.sendSetupPacket(getDescriptorPacket(DescriptorType.Configration, 9));
        break;
      case 'set_config':
        this.state = 'set_line';
        this.sendSetup(this.lineStatePacket());
        break;
      case 'set_line':
        this.state = 'ready'; this.ctrlBusy = false;
        if (!this.configured) {
          this.configured = true;
          this.h.event('usb_configured', { in_ep: this.inEndpoint, out_ep: this.outEndpoint, dtr: this.dtr });
        }
        this.pump();
        this.nextCtrl();
        break;
      case 'ready':
        this.ctrlBusy = false;
        this.nextCtrl();
        break;
    }
  }
  nextCtrl() {
    if (this.ctrlBusy || this.state !== 'ready' || !this.ctrlQueue.length) return;
    this.sendSetup(this.ctrlQueue.shift()());
  }
  setLineState(dtr, rts) {
    this.dtr = dtr; this.rts = rts;
    if (!this.attached) return;
    this.ctrlQueue.push(() => this.lineStatePacket());
    this.nextCtrl();
  }
  onOutArmed(ep, size) {
    if (ep !== this.outEndpoint || ep <= 0) return;
    this.pendingReadSize = size;
    this.pump();
  }
  send(bytes) {
    if (!this.attached) { this.h.stats.h2dDropped += bytes.length; return; }
    this.queue.push(bytes); this.qbytes += bytes.length;
    this.pump();
  }
  pump() {
    if (this.pendingReadSize == null || !this.qbytes || !this.attached || this.state !== 'ready') return;
    const n = Math.min(this.pendingReadSize, this.qbytes);
    const out = new Uint8Array(n);
    let k = 0;
    while (k < n) {
      const head = this.queue[0];
      const take = Math.min(head.length, n - k);
      out.set(head.subarray(0, take), k); k += take;
      if (take === head.length) this.queue.shift(); else this.queue[0] = head.subarray(take);
    }
    this.qbytes -= n; this.pendingReadSize = null;
    this.h.onHostDelivered(out);
    this.usb.endpointReadDone(this.outEndpoint, out);
  }
  setReading(on) {
    this.reading = on;
    if (on && this.attached) this.releaseDeferred();
  }
  releaseDeferred() {
    const offs = [...this.deferred];
    this.deferred.clear();
    for (const off of offs) {
      const v = this.chip.mcu.usbDPRAMView.getUint32(off, true);
      if ((v & USB_BUF_CTRL_AVAILABLE) || ((v >>> 16) & USB_BUF_CTRL_AVAILABLE)) this.origDPRAM(off, v);
    }
  }
  detach() {
    if (!this.attached) return;
    this.attached = false;
    this.h.stats.h2dDropped += this.qbytes;
    this.queue = []; this.qbytes = 0; this.pendingReadSize = null;
    this.state = 'detached';
    this.suspendAlarm.schedule(3_000_000); // bus idle for 3 ms -> device sees SUSPEND
  }
  attach() {
    if (this.attached) return;
    this.attached = true;
    this.suspendAlarm.cancel();
    this.deferred.clear();
    this.resetEnum();
    this.usb.sieStatus &= ~SIE_SUSPENDED;
    this.usb.sieStatusUpdated();
    if (this.enabled) this.usb.resetDevice(); // bus reset -> full re-enumeration
  }
}

// ---------------------------------------------------------------------------------------------
// Edge writer
// ---------------------------------------------------------------------------------------------
class EdgeWriter {
  constructor(file, detail, maxRows, onLimit) {
    this.fd = fs.openSync(file, 'w'); this.detail = detail; this.buf = []; this.count = 0;
    this.maxRows = maxRows; this.onLimit = onLimit; this.truncated = false;
    this.buf.push(detail ? 't_ns,pin,level,state\n' : 't_ns,pin,level\n');
  }
  row(t, pin, level, state) {
    if (this.count >= this.maxRows) {
      if (!this.truncated) { this.truncated = true; this.onLimit(); }
      return;
    }
    this.buf.push(this.detail ? `${Math.round(t)},${pin},${level},${state}\n` : `${Math.round(t)},${pin},${level}\n`);
    this.count++;
    if (this.buf.length >= 8192) this.flush();
  }
  flush() { if (this.buf.length) { fs.writeSync(this.fd, this.buf.join('')); this.buf = []; } }
  close() { this.flush(); fs.closeSync(this.fd); }
}

const STATE_NAMES = ['low', 'high', 'in', 'in_pu', 'in_pd', 'in_keep'];

// ---------------------------------------------------------------------------------------------
// Harness
// ---------------------------------------------------------------------------------------------
class Harness {
  constructor() {
    this.bootrom = loadBootrom();
    const fl = buildFlash();
    this.flashImage = fl.flash;
    this.info = { uf2: fl.uf2Path, uf2_blocks: fl.blocks, files: fl.files };
    this.speed = Number(opt.speed) || 0;
    this.maxSimNs = opt['max-sim-ms'] != null ? Number(opt['max-sim-ms']) * 1e6 : null;
    this.maxWallMs = Number(opt['max-wall-s']) * 1000;
    this.cpuFollow = opt['cpu-clock'] !== '125';
    this.loopback = !opt['no-pad-loopback'];
    this.wdtReset = !opt['no-wdt-reset'];
    this.tBase = 0; this.resets = 0;
    this.ext = new Array(NUM_GPIO).fill(null);
    this.ext[VBUS_PIN] = Number(opt.vbus) ? 1 : 0;
    this.padLevel = new Array(NUM_GPIO).fill(0);
    this.padState = new Array(NUM_GPIO).fill(-1);
    this.recPins = new Set();
    if (opt.edges) {
      const spec = opt.pins ?? 'all';
      if (spec === 'all') for (let i = 0; i < NUM_GPIO; i++) this.recPins.add(i);
      else for (const p of spec.split(',').filter(Boolean)) this.recPins.add(Number(p));
      this.edges = new EdgeWriter(opt.edges, opt['edge-detail'], Number(opt['max-edges']),
        () => this.event('edges_limit', { rows: Number(opt['max-edges']), note: 'edge recording stopped (--max-edges)' }));
    }
    this.recLevel = new Map();
    this.hostFlags = { attached: true, reading: true, dtr: true, rts: true };
    this.stats = { d2h: 0, h2d: 0, h2dDropped: 0 };
    this.serialClient = null; this.pendingOut = []; this.pendingOutBytes = 0;
    this.ctrlClients = new Set();
    this.eventLog = [];
    this.eventsFd = opt.events ? fs.openSync(opt.events, 'w') : null;
    this.serialLogFd = opt['serial-log'] ? fs.openSync(opt['serial-log'], 'w') : null;
    this.transcriptFd = opt.transcript ? fs.openSync(opt.transcript, 'w') : null;
    this.logger = new HarnessLogger();
    this.exitOn = opt['exit-on'] ? new RegExp(opt['exit-on']) : null; this.exitTail = '';
    this.paused = !!opt['start-paused'];
    this.started = false; this.stopped = false;
    this.sliceScheduled = false; this.idle = false; this.resetPending = null;
    this.runWaiters = []; this.runTarget = null;
    this.wallStart = null; this.anchorWall = 0; this.anchorEmu = 0;
    this.busyWallMs = 0; this.inputClosed = false;
    this.chip = null;
    this.createChip(this.flashImage, null);
  }

  now() { return this.tBase + this.chip.clock.nanos; }
  wallMs() { return this.wallStart == null ? 0 : performance.now() - this.wallStart; }

  event(name, data = {}) {
    const e = { event: name, t_ns: Math.round(this.now()), wall_ms: Math.round(this.wallMs()), ...data };
    this.eventLog.push(e);
    if (this.eventLog.length > 10000) this.eventLog.shift();
    const line = JSON.stringify(e) + '\n';
    if (this.eventsFd != null) fs.writeSync(this.eventsFd, line);
    for (const c of this.ctrlClients) c.write(line);
    if (!opt.quiet) log(`event ${line.trim()}`);
  }

  createChip(flash, carry) {
    const clock = new SimulationClock();
    const mcu = new RP2040(clock);
    mcu.logger = this.logger;
    mcu.loadBootrom(this.bootrom); // note: resets the chip and erases mcu.flash
    mcu.flash.set(flash);
    const chip = { clock, mcu, watchdog: mcu.peripherals[0x40058] };
    this.chip = chip; // pin listeners and event timestamps below refer to the new chip
    if (carry) {
      chip.watchdog.reason = carry.reason;
      chip.watchdog.scratchData.set(carry.scratch);
    }
    if (!opt['stock-pio']) chip.pio = installPIO(chip);
    this.cpuCycleNs = this.cpuFollow ? 1e9 / mcu.clkSys : 8;
    mcu.addClockListener((hz) => { if (this.cpuFollow) this.cpuCycleNs = 1e9 / hz; });
    chip.watchdog.onWatchdogTrigger = () => {
      // rp2040js bug workaround: on expiry (counter 0, top 0xffffffff) its periodic alarm reschedules itself
      // 2^32 >>> 0 = 0 ns ahead, i.e. forever at the same instant. Stop it: the chip is rebuilt anyway.
      chip.watchdog.alarm.enable = false;
      chip.watchdog.timer.enable = false;
      const why = chip.watchdog.reason === 2 ? 'force' : 'timer';
      if (this.wdtReset) { if (!this.resetPending) this.resetPending = { cause: `watchdog_${why}` }; }
      else this.event('watchdog_trigger', { reason: why, note: 'reset disabled' });
    };
    // pads
    for (let i = 0; i < NUM_GPIO; i++) {
      const pin = mcu.gpio[i];
      pin.addListener((state) => this.onPinState(chip, i, state));
    }
    for (let i = 0; i < NUM_GPIO; i++) this.onPinState(chip, i, mcu.gpio[i].value, true);
    chip.cdc = new CdcHost(this, chip, this.hostFlags);
    mcu.core.PC = 0x10000000; // straight into boot2 in flash, as the rp2040js demo does
    return chip;
  }

  onPinState(chip, i, state, init = false) {
    if (chip !== this.chip) return; // a discarded chip (after a reset)
    let level;
    if (state === GPIOPinState.High) level = 1;
    else if (state === GPIOPinState.Low) level = 0;
    else if (this.ext[i] != null) level = this.ext[i];
    else if (state === GPIOPinState.InputPullUp) level = 1;
    else if (state === GPIOPinState.InputPullDown) level = 0;
    else level = this.padLevel[i]; // floating or bus keeper: hold the last level
    const pin = chip.mcu.gpio[i];
    const changed = level !== this.padLevel[i];
    this.padLevel[i] = level;
    if ((this.loopback || this.ext[i] != null) && (changed || init)) pin.setInputValue(!!level);
    else if (!this.loopback && init) pin.setInputValue(false);
    if (this.edges && this.recPins.has(i)) {
      const prev = this.recLevel.get(i);
      const stateChanged = state !== this.padState[i];
      if (prev === undefined || prev !== level || (this.edges.detail && stateChanged)) {
        this.edges.row(this.now(), i, level, STATE_NAMES[state] ?? state);
        this.recLevel.set(i, level);
      }
    }
    this.padState[i] = state;
  }

  setExternal(pin, level) {
    this.ext[pin] = level == null ? null : (level ? 1 : 0);
    const p = this.chip.mcu.gpio[pin];
    this.onPinState(this.chip, pin, p.value, true);
    this.kick();
  }

  // ---- serial plumbing ----
  onDeviceSerial(buf) {
    const b = Buffer.from(buf);
    this.stats.d2h += b.length;
    if (this.serialLogFd != null) fs.writeSync(this.serialLogFd, b);
    if (this.transcriptFd != null) fs.writeSync(this.transcriptFd, JSON.stringify({ t_ns: Math.round(this.now()), dir: 'd2h', text: b.toString('latin1') }) + '\n');
    this.pendingOut.push(b); this.pendingOutBytes += b.length;
    if (this.exitOn) {
      this.exitTail = (this.exitTail + b.toString('latin1')).slice(-8192);
      if (this.exitOn.test(this.exitTail)) { this.exitOn = null; this.exitRequested = true; }
    }
    if (this.pendingOutBytes > 4 << 20) { // no reader for a long time: keep the newest 4 MB
      const all = Buffer.concat(this.pendingOut);
      this.pendingOut = [all.subarray(all.length - (2 << 20))]; this.pendingOutBytes = 2 << 20;
    }
  }
  onHostDelivered(bytes) {
    this.stats.h2d += bytes.length;
    if (this.transcriptFd != null) fs.writeSync(this.transcriptFd, JSON.stringify({ t_ns: Math.round(this.now()), dir: 'h2d', text: Buffer.from(bytes).toString('latin1') }) + '\n');
  }
  flushOut() {
    if (!this.pendingOutBytes) return;
    const data = Buffer.concat(this.pendingOut);
    if (opt.stdio) { process.stdout.write(data); }
    else if (this.serialClient) { this.serialClient.write(data); }
    else return; // keep until a client connects
    this.pendingOut = []; this.pendingOutBytes = 0;
  }
  hostSend(buf) { this.chip.cdc.send(new Uint8Array(buf)); this.kick(); }

  // ---- run loop ----
  start() {
    if (this.started) return;
    this.started = true;
    this.wallStart = performance.now();
    this.reanchor();
    this.event('start', { info: this.info });
    this.kick();
  }
  reanchor() { this.anchorWall = performance.now(); this.anchorEmu = this.now(); }
  allowedNs() { return this.anchorEmu + (performance.now() - this.anchorWall) * 1e6 * this.speed; }
  kick() {
    this.idle = false;
    if (!this.started || this.stopped || this.sliceScheduled) return;
    this.sliceScheduled = true;
    setImmediate(() => this.slice());
  }

  slice() {
    this.sliceScheduled = false;
    if (this.stopped) return;
    if (this.paused && this.runTarget == null) { this.flushOut(); return; }
    const chip = this.chip, core = chip.mcu.core, clock = chip.clock;
    const w0 = performance.now();
    let limit = Infinity; // chip-local ns
    if (this.runTarget != null) limit = Math.min(limit, this.runTarget - this.tBase);
    if (this.maxSimNs != null) limit = Math.min(limit, this.maxSimNs - this.tBase);
    if (this.speed > 0) limit = Math.min(limit, this.allowedNs() - this.tBase);
    let idle = false;
    try {
      outer: for (;;) {
        for (let i = 0; i < 20000; i++) {
          if (core.waiting) {
            const a = clock.nextAlarm;
            if (a === null) { idle = true; break outer; }
            if (a.nanos > limit) { if (limit > clock.nanos) clock.tick(limit - clock.nanos); break outer; }
            clock.tick(Math.max(0, a.nanos - clock.nanos));
          } else {
            if (clock.nanos >= limit) break outer;
            const cycles = core.executeInstruction();
            clock.tick(cycles * this.cpuCycleNs);
          }
          if (this.resetPending) break outer;
        }
        if (performance.now() - w0 > 25) break;
      }
    } catch (err) {
      this.event('emulator_error', { message: String(err && err.stack || err) });
      return this.stop('emulator_error');
    }
    this.busyWallMs += performance.now() - w0;
    if (this.resetPending) this.doReset();
    else if (idle) {
      // CPU asleep and nothing scheduled: nothing can happen until outside input arrives.
      if (this.runTarget != null && this.runTarget - this.tBase > clock.nanos) clock.tick(this.runTarget - this.tBase - clock.nanos);
      else if (this.speed > 0) { const a = this.allowedNs() - this.tBase; if (a > clock.nanos) clock.tick(a - clock.nanos); }
    }
    this.flushOut();
    if (this.edges && this.edges.buf.length > 2048) this.edges.flush();
    const t = this.now();
    if (this.runTarget != null && t >= this.runTarget - 1e-6) {
      this.runTarget = null; this.paused = true;
      const ws = this.runWaiters; this.runWaiters = [];
      for (const w of ws) w();
    }
    if (this.exitRequested) return this.stop('exit_on');
    if (this.maxSimNs != null && t >= this.maxSimNs) return this.stop('max_sim');
    if (this.wallMs() > this.maxWallMs) return this.stop('max_wall');
    if (this.paused && this.runTarget == null) return;
    if (idle && this.speed <= 0 && this.runTarget == null) {
      this.idle = true;
      if (this.inputClosed) return this.stop('idle_no_input'); // stdio EOF: nothing can wake it
      return;
    }
    if (this.speed > 0 && (idle || t >= this.allowedNs() - 1)) {
      setTimeout(() => this.kick(), 2);
      return;
    }
    this.kick();
  }

  doReset() {
    const cause = this.resetPending.cause;
    this.resetPending = null;
    const old = this.chip;
    const flash = old.mcu.flash.slice(0, FLASH_SIZE);
    const carry = { reason: old.watchdog.reason, scratch: old.watchdog.scratchData.slice() };
    if (cause === 'external') carry.reason = 0;
    this.resets++;
    this.event('chip_reset', { cause, resets: this.resets }); // timestamp before tBase moves on
    this.tBase += old.clock.nanos;
    for (const s of old.pio || []) s.stop();
    if (!old.pio) for (const p of old.mcu.pio) p.stop(); // --stock-pio: stop its setTimeout loop
    old.cdc.queue = [];
    this.createChip(flash, carry);
  }

  stop(reason) {
    if (this.stopped) return;
    this.stopped = true;
    this.flushOut();
    const wall = this.wallMs() / 1000, t = this.now();
    const summary = {
      reason, t_ns: Math.round(t), wall_s: +wall.toFixed(3),
      emu_per_wall: wall > 0 ? +((t / 1e9) / wall).toFixed(4) : null,
      busy_wall_s: +(this.busyWallMs / 1000).toFixed(3),
      emu_per_busy_wall: this.busyWallMs > 0 ? +((t / 1e6) / this.busyWallMs).toFixed(4) : null,
      resets: this.resets, edges: this.edges ? this.edges.count : 0,
      edges_truncated: this.edges ? this.edges.truncated : false,
      serial_d2h_bytes: this.stats.d2h, serial_h2d_bytes: this.stats.h2d,
      serial_h2d_dropped: this.stats.h2dDropped, rp2040js_warnings: this.logger.count,
    };
    this.event('stopped', summary);
    if (this.edges) this.edges.close();
    for (const fd of [this.eventsFd, this.serialLogFd, this.transcriptFd]) if (fd != null) fs.closeSync(fd);
    for (const w of this.runWaiters) w();
    emit({ event: 'exit', ...summary });
    const done = () => process.exit(0);
    if (this.serialClient) this.serialClient.end(done); else setTimeout(done, 10);
    setTimeout(done, 500);
  }

  // ---- control protocol ----
  handleCtrl(sock, msg) {
    const reply = (o) => sock.write(JSON.stringify({ id: msg.id, ok: true, ...o }) + '\n');
    const fail = (e) => sock.write(JSON.stringify({ id: msg.id, ok: false, error: e }) + '\n');
    const cdc = this.chip.cdc;
    switch (msg.cmd) {
      case 'time':
        return reply({ t_ns: Math.round(this.now()), wall_s: +(this.wallMs() / 1000).toFixed(3), busy_wall_s: +(this.busyWallMs / 1000).toFixed(3), paused: this.paused, idle: this.idle, resets: this.resets, started: this.started });
      case 'stats':
        return reply({ t_ns: Math.round(this.now()), wall_s: +(this.wallMs() / 1000).toFixed(3), resets: this.resets, edges: this.edges ? this.edges.count : 0, ...this.stats, clk_sys: this.chip.mcu.clkSys, cpu_cycle_ns: this.cpuCycleNs, pio_ticks: (this.chip.pio || []).map((s) => s.ticks), usb_state: cdc.state, warnings: [...this.logger.seen].slice(0, 50) });
      case 'start': this.start(); return reply({});
      case 'pause': this.paused = true; return reply({ t_ns: Math.round(this.now()) });
      case 'resume': this.paused = false; this.reanchor(); this.start(); this.kick(); return reply({ t_ns: Math.round(this.now()) });
      case 'run_for':
      case 'run_until': {
        const target = msg.cmd === 'run_for' ? this.now() + Number(msg.ns) : Number(msg.t_ns);
        this.runTarget = this.runTarget == null ? target : Math.max(this.runTarget, target);
        this.runWaiters.push(() => reply({ t_ns: Math.round(this.now()) }));
        this.reanchor(); this.start(); this.kick();
        return;
      }
      case 'host_read': cdc.setReading(!!msg.on); this.hostFlags.reading = !!msg.on; this.event('host_read', { on: !!msg.on }); this.kick(); return reply({});
      case 'dtr': {
        const rts = msg.rts == null ? cdc.rts : !!msg.rts;
        this.hostFlags.dtr = !!msg.on; this.hostFlags.rts = rts;
        cdc.setLineState(!!msg.on, rts); this.event('dtr', { on: !!msg.on, rts }); this.kick(); return reply({});
      }
      case 'detach':
        cdc.detach(); this.hostFlags.attached = false; this.event('usb_detach', {});
        this.setExternal(VBUS_PIN, 0); return reply({});
      case 'attach':
        this.hostFlags.attached = true; this.setExternal(VBUS_PIN, 1);
        cdc.attach(); this.event('usb_attach', {}); this.kick(); return reply({});
      case 'reset': this.resetPending = { cause: 'external' }; this.kick(); return reply({});
      case 'set_input': {
        const pin = Number(msg.pin);
        if (!(pin >= 0 && pin < NUM_GPIO)) return fail('bad pin');
        this.setExternal(pin, msg.level == null ? null : Number(msg.level));
        return reply({ pin, level: this.padLevel[pin] });
      }
      case 'pins':
        return reply({ t_ns: Math.round(this.now()), levels: this.padLevel.slice(), states: this.chip.mcu.gpio.map((p) => STATE_NAMES[p.value]), funcsel: this.chip.mcu.gpio.map((p) => p.functionSelect) });
      case 'events': return reply({ events: this.eventLog.slice(Number(msg.since || 0)) });
      case 'flush': if (this.edges) this.edges.flush(); return reply({});
      case 'quit': reply({}); return this.stop('quit');
      default: return fail(`unknown cmd ${msg.cmd}`);
    }
  }
}

// ---------------------------------------------------------------------------------------------
// main
// ---------------------------------------------------------------------------------------------
const H = new Harness();

function listen(spec, onConn) {
  return new Promise((resolve, reject) => {
    const { host, port } = hostPort(spec);
    const srv = net.createServer(onConn);
    srv.on('error', reject);
    srv.listen(port, host, () => resolve(srv));
  });
}

const ctrlSrv = await listen(opt.ctrl, (sock) => {
  H.ctrlClients.add(sock);
  sock.setNoDelay(true);
  let buf = '';
  sock.on('data', (d) => {
    buf += d.toString();
    let i;
    while ((i = buf.indexOf('\n')) >= 0) {
      const line = buf.slice(0, i).trim(); buf = buf.slice(i + 1);
      if (!line) continue;
      let msg;
      try { msg = JSON.parse(line); } catch { sock.write(JSON.stringify({ ok: false, error: 'bad json' }) + '\n'); continue; }
      try { H.handleCtrl(sock, msg); } catch (e) { sock.write(JSON.stringify({ id: msg.id, ok: false, error: String(e) }) + '\n'); }
    }
  });
  sock.on('close', () => H.ctrlClients.delete(sock));
  sock.on('error', () => H.ctrlClients.delete(sock));
});

let serialAddr = null;
if (opt.stdio) {
  process.stdin.on('data', (d) => H.hostSend(d));
  process.stdin.on('end', () => { H.inputClosed = true; if (H.idle) H.stop('idle_no_input'); });
} else {
  const serialSrv = await listen(opt.sock, (sock) => {
    if (H.serialClient) { sock.end(); return; }
    H.serialClient = sock;
    sock.setNoDelay(true);
    H.event('serial_client', { connected: true });
    sock.on('data', (d) => H.hostSend(d));
    const gone = () => { if (H.serialClient === sock) { H.serialClient = null; H.event('serial_client', { connected: false }); } };
    sock.on('close', gone); sock.on('error', gone);
    if (!opt['start-paused']) H.start();
    H.flushOut();
  });
  const a = serialSrv.address();
  serialAddr = `${a.address}:${a.port}`;
}
const ca = ctrlSrv.address();
emit({ event: 'ready', serial: serialAddr, ctrl: `${ca.address}:${ca.port}`, pid: process.pid, ...H.info });

if ((opt.stdio || opt['no-wait-client']) && !opt['start-paused']) H.start();
process.on('SIGINT', () => H.stop('sigint'));
process.on('SIGTERM', () => H.stop('sigterm'));
// Wall-clock guard even while idle or paused
setInterval(() => { if (H.started && H.wallMs() > H.maxWallMs) H.stop('max_wall'); }, 500).unref();

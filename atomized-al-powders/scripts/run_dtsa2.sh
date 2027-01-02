#!/usr/bin/env bash
# Run a Jython script against NIST DTSA-II Polaris 2026-10-07 (EPQ 15.1.58), headless.
#   DTSA2_HOME  folder of the installed DTSA-II (the jars); install it with
#               java -jar dtsa2_Polaris_nojre.jar -options opts.properties   (opts: INSTALL_PATH=...)
#               from https://www.cstl.nist.gov/div837/837.02/epq/dtsa2/installation.html
#   JAVA26      a Java 26 runtime: EPQ 15.1.58 is compiled for class-file version 70 with preview features
# Usage: DTSA2_HOME=/tmp/dtsa/install JAVA26=/path/to/jdk-26 scripts/run_dtsa2.sh scripts/dtsa2_matrix_check.py
set -euo pipefail
: "${DTSA2_HOME:?set DTSA2_HOME}" "${JAVA26:?set JAVA26}"
CP=$(ls "$DTSA2_HOME"/*.jar | tr '\n' ':')
CACHE=$(mktemp -d)
exec "$JAVA26/bin/java" --enable-preview -Djava.awt.headless=true -Dpython.home="$DTSA2_HOME/Lib" \
  -Dpython.cachedir="$CACHE" -Dpython.cachedir.skip=false -Dpython.console.encoding=UTF-8 \
  -cp "$CP" org.python.util.jython "$@"

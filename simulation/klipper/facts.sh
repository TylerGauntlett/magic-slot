#!/usr/bin/env bash
# Print, from the pinned Klipper checkout, the documentation sections and source lines our config and ICD-03 rely
# on, then fail if one of the error messages the service is told to recognise is no longer in the source.
# Agent sessions cannot read klipper3d.org or the Klipper repository; CI can (PROTOCOL ladder, rung 2), so the
# job log of `sim-klipper` is where these facts are read. Usage: facts.sh <klipper checkout>
set -uo pipefail
K="$1"
sec() {  # sec FILE 'heading regex'  -> that section up to the next heading of the same or higher level
  awk -v pat="$2" '
    /^##+ / { if (on && length($1) <= lvl) on=0; if (!on && index($0, pat) == 1) { on=1; lvl=length($1) } }
    on' "$K/docs/$1" | head -"${3:-80}"
  echo "-----"
}
echo "=== FACTS: Config_Reference"
sec Config_Reference.md '### [homing_override]'
sec Config_Reference.md '### [probe]' 70
sec Config_Reference.md '### [save_variables]'
sec Config_Reference.md '### [idle_timeout]'
sec Config_Reference.md '### [output_pin]' 60
sec Config_Reference.md '### [gcode_macro]' 60
sec Config_Reference.md '### [stepper]' 110
sec Config_Reference.md '### [respond]' 30
sec Config_Reference.md '### [force_move]' 30
echo "=== FACTS: G-Codes"
sec G-Codes.md '#### PROBE' 40
sec G-Codes.md '#### SAVE_VARIABLE' 30
sec G-Codes.md '#### SET_GCODE_VARIABLE' 30
sec G-Codes.md '#### SET_KINEMATIC_POSITION' 30
sec G-Codes.md '#### QUERY_PROBE' 20
echo "=== FACTS: Command_Templates"
sed -n 1,400p "$K/docs/Command_Templates.md" | grep -n -i -E -B2 -A12 'evaluated in entirety|^### (Save Variables|Variables|The "printer" Variable|Macro parameters|Template expansion|Actions)' | head -260
echo "=== FACTS: Status_Reference"
for s in probe toolhead output_pin idle_timeout save_variables gcode_move; do sec Status_Reference.md "## $s" 40; done
echo "=== FACTS: source strings"
grep -rn -E 'No trigger on|triggered prior to movement|samples exceed|Move out of range|Must home|Lost communication with MCU|Shutdown due to|Printer is not ready|still triggered after retract|message_shutdown|message_restart|Unknown command|Malformed command' "$K/klippy" --include=*.py | cut -c1-220 | head -60
echo "=== FACTS: jinja env and gcode error handling"
grep -n -E 'jinja2\.Environment|ext\.' "$K/klippy/extras/gcode_macro.py"
grep -n -B3 -A12 'def _process_commands' "$K/klippy/gcode.py" | head -5
grep -n -A14 'except self.error as e' "$K/klippy/gcode.py" | head -40
grep -n -A25 'def run_probe' "$K/klippy/extras/probe.py" | head -70
echo "=== FACTS: how gcode responses are written"
grep -n -B2 -A14 'def respond_raw' "$K/klippy/gcode.py"
grep -n -A8 'def _respond_error' "$K/klippy/gcode.py"
grep -n -B3 -A25 'def _process_data' "$K/klippy/gcode.py" | head -60
echo "=== FACTS: stock config for the SKR Mini E3 V3.0"
cat "$K/config/generic-bigtreetech-skr-mini-e3-v3.0.cfg"
echo "=== FACTS: what a macro error looks like to the caller"
sed -n 60,100p "$K/klippy/extras/gcode_macro.py"
grep -n -B4 -A30 'def get_status' "$K/klippy/extras/output_pin.py" | head -60
grep -n -A12 'is_fileinput' "$K/klippy/gcode.py" | head -60
echo "=== FACTS: what a failed home does to the motors"
grep -n -B6 -A6 'motor_off' "$K/klippy/extras/homing.py"
echo "=== FACTS: where a homing move ended, in motor steps (T-0369)"
sec Config_Reference.md '### [endstop_phase]' 40
sec Status_Reference.md '## endstop_phase' 30
sec Status_Reference.md '## stepper_enable' 15
cat "$K/klippy/extras/endstop_phase.py"
sed -n 1,140p "$K/klippy/extras/idle_timeout.py"
grep -n -A45 'def home_wait' "$K/klippy/mcu.py" | head -80
sed -n 1,140p "$K/klippy/extras/homing.py"
echo "=== FACTS: reading a home switch outside HOME, and homing one axis from inside homing_override (T-0494)"
sec G-Codes.md '#### QUERY_ENDSTOPS' 10
sec Status_Reference.md '## query_endstops' 12
sed -n '/def cmd_QUERY_ENDSTOPS(/,/respond_raw/p' "$K/klippy/extras/query_endstops.py"
grep -n -A5 'if self.in_script' "$K/klippy/extras/homing_override.py"
echo "=== FACTS: messages ICD-03 section 3 tells the service to recognise"
missing=0
while IFS= read -r msg; do
  if grep -rqF -- "$msg" "$K/klippy" --include=*.py; then echo "present: $msg"; else echo "MISSING: $msg"; missing=1; fi
done <<'MSGS'
Error evaluating '%s': %s
No trigger on %s after full movement
Endstop %s still triggered after retract
Probe triggered prior to movement
Probe samples exceed samples_tolerance
Must home before probe
Must home axis first
Move out of range
Lost communication with MCU '%s'
Shutdown due to webhooks request
MSGS
echo "=== FACTS: probe parameters TOUCH and B-002 rely on (T-0137)"
# TOUCH's finding probe passes PROBE_SPEED=; [probe] samples_result is a choice of median or average. Klipper ignores
# a parameter it does not read, so B-002's PROBE_ACCURACY must say PROBE_SPEED=, not SPEED= (checked in batch mode).
while IFS= read -r src; do
  if grep -qF -- "$src" "$K/klippy/extras/probe.py"; then echo "present: $src"; else echo "MISSING: $src"; missing=1; fi
done <<'SRC'
gcmd.get_float("PROBE_SPEED", self.speed, above=0.)
config.getchoice('samples_result', atypes,
if max(z_positions)-min(z_positions) > params['samples_tolerance']:
SRC
exit $missing

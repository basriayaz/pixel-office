S=$HOME/Documents/Arellah/yapim/arellah; B=/Applications/Blender.app/Contents/MacOS/Blender; T=$1; shift
if [ "$1" = sim ]; then shift; perl -e 'alarm 60; exec @ARGV' $B -b $S/work.blend --factory-startup -P $S/real1.py > $S/r1.log 2>&1; grep -E "^done|Error|line" $S/r1.log; fi
$B -b $S/stage1.blend --factory-startup -P $S/detail.py > $S/d.log 2>&1; grep -E "^done|Error|line " $S/d.log
for v in "$@"; do $B -b $S/stage2.blend --factory-startup -P $S/view.py -- $T $v > $S/v_$v.log 2>&1 & done; wait; ls $S/${T}_*.png

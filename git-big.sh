#!/bin/zsh
# GitHub takes no file over 100 MB. The few that are larger stand in git as pieces, in a folder beside them called <file>.parts/
#   ./git-big.sh split   before a commit, after one of them changed        ./git-big.sh join   after a clone: puts them together again and checks them
cd "${0:A:h}" || exit 1
if [[ $1 == split ]]; then
  while IFS= read -r f; do
    f=${f%$'\r'}; [[ -f $f ]] || continue; s=$(shasum -a 256 "$f" | cut -d' ' -f1); [[ -f $f.parts/sha256 && $(<"$f.parts/sha256") == $s ]] && continue
    mkdir -p "$f.parts"; rm -f "$f.parts"/part-??; split -b 90m "$f" "$f.parts/part-"; print -r -- $s > "$f.parts/sha256"; print "split  $f"
  done < .git-big
elif [[ $1 == join ]]; then
  while IFS= read -r f; do
    [[ -d $f.parts ]] || continue; [[ -f $f ]] && { print "there already  $f"; continue; }
    cat "$f.parts"/part-?? > "$f.joining"; if [[ $(shasum -a 256 "$f.joining" | cut -d' ' -f1) == $(<"$f.parts/sha256") ]]; then mv "$f.joining" "$f"; print "joined  $f"; else print "BROKEN  $f"; exit 1; fi
  done < .git-big
else print "split or join"; exit 1; fi

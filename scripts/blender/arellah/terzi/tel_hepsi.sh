#!/bin/bash
# every strand style again, three at a time
cd "$(dirname "$0")"; printf '%s\n' "uzunduz 36000" "dalgali 36000" "lob 34000" "kutkisa 32000" "yuksekat 32000" "alcakat 32000" "alcaktopuz 32000" "yarimtoplu 36000" "perdekahkul 36000" "pixie 27000" | xargs -P3 -L1 ./tel.sh; NOKTA=56 ./tel.sh kivircik 34000 & NOKTA=34 ./tel.sh dagiktopuz 32000 & wait

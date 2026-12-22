#!/usr/bin/env bash
# Peringatan desktop berisi baris [GAGAL]/[BASI] percobaan terakhir, supaya sumber yang bermasalah langsung terlihat.
# Rentang 1 jam mencakup percobaan terakhir, yang berjarak satu RestartSec (30 menit) dari peringatan ini.
detail=$(journalctl --user --unit=laut-markets.service --since=-1h --output=cat --no-pager \
         | grep -E '^\[(GAGAL|BASI)\]' | awk '!seen[$0]++' | tail -n 6)
exec notify-send --urgency=critical --app-name=Laut-Bercerita --icon=dialog-error \
     "Arsip pasar gagal, semua percobaan habis" \
     "${detail:-Tidak ada baris [GAGAL]/[BASI]. Cek: journalctl --user -u laut-markets.service -n 50}"

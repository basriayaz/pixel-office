"""Brings recorded motions in: python3 hareket_al.py yuruyus_d bekleme_d ..."""
import sys; from al_ortak import HAREKET; from sessiz import sessiz
print(sessiz("\n".join((HAREKET%n).rstrip()+"\nunreal.log('SESSIZ %s %%.2f s'%%a.get_play_length())"%n for n in sys.argv[1:])))

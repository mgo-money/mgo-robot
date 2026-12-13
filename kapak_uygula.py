"""Yayindaki videonun kapagini degistirir. Kullanim: python kapak_uygula.py <video_adi.mp4> <kapak.jpg>"""
import sys
import youtube_yukle as yy
yy.kapak_degistir(sys.argv[1], sys.argv[2])

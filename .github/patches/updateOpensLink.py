#!/usr/bin/env python3
"""Dosbil: Guncelle butonu RustDesk'in imzali guncelleyicisi yerine
bizim sabit indirme linkimizi acsin (sessiz kurulum exe'si iner)."""
P = "flutter/lib/desktop/pages/desktop_home_page.dart"
s = open(P, encoding="utf-8").read()
old = """      if (isToUpdate) {
        onPressed = () {
          handleUpdate(updateUrl);
        };
      }
"""
if "Dosbil: guncelle linki" in s:
    print("updateOpensLink: zaten uygulanmis")
else:
    assert s.count(old) == 1, "updateOpensLink: capa bulunamadi"
    s = s.replace(old, "      // Dosbil: guncelle linki - buton sabit indirme linkini acar\n", 1)
    open(P, "w", encoding="utf-8").write(s)
    print("updateOpensLink: uygulandi")

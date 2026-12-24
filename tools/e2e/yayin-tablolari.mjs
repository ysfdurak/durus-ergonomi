// REBA ve RULA puan tabloları: YAYINDAN alınmış hâliyle (DUR-04, 24 Aralık 2026). Uygulamadan ya da referans.mjs'ten kopyalanmadı;
// belgelerin metninden betikle çıkarıldı, satır ve sütun düzeni yayındakidir. Elle değiştirme: yayın yeniden okunursa güncellenir.
//
// RULA: Diego-Mas, J. A. "Evaluación postural mediante el método RULA". Ergonautas, Universitat Politècnica de València, 2015.
//   Tablo 13 (A), 14 (B), 17 (C). https://www.ergonautas.upv.es/metodos/rula/rula-ayuda.php
//   Okunan nüsha: sayfanın 25 Ekim 2020 tarihli PDF'i, UNIMINUTO deposu:
//   https://repository.uniminuto.edu/bitstream/10656/12402/4/Anexo%203.%20M%c3%a9todo%20RULA%20-%20Rapid%20Upper%20Limb%20Assessment.pdf
// REBA: Nogareda Cuixart, S. "NTP 601: Carga postural. Método REBA". INSST (İspanya İş Sağlığı ve Güvenliği Enstitüsü).
//   Şekil 3 (A), 4 (B), 5 (C). https://www.insst.es/documents/94886/7861730/ntp_601.pdf
// Erişim: 24 Aralık 2026. İki yayın da McAtamney ve Corlett (1993) ile Hignett ve McAtamney'yi (2000) kaynak gösterir; özgün
// makalelere (ücretli) bakılmadı.
export const YAYIN = {
  // satır: üst kol 1–6 × ön kol 1–3; sütun: bilek 1–4 × bilek dönüşü 1–2
  rulaA: `
    1 2 2 2 2 3 3 3
    2 2 2 2 3 3 3 3
    2 3 3 3 3 3 4 4
    2 3 3 3 3 4 4 4
    3 3 3 3 3 4 4 4
    3 4 4 4 4 4 5 5
    3 3 4 4 4 4 5 5
    3 4 4 4 4 4 5 5
    4 4 4 4 4 5 5 5
    4 4 4 4 4 5 5 5
    4 4 4 4 4 5 5 5
    4 4 4 5 5 5 6 6
    5 5 5 5 5 6 6 7
    5 6 6 6 6 7 7 7
    6 6 6 7 7 7 7 8
    7 7 7 7 7 8 8 9
    8 8 8 8 8 9 9 9
    9 9 9 9 9 9 9 9`,
  // satır: boyun 1–6; sütun: gövde 1–6 × bacak 1–2
  rulaB: `
    1 3 2 3 3 4 5 5 6 6 7 7
    2 3 2 3 4 5 5 5 6 7 7 7
    3 3 3 4 4 5 5 6 6 7 7 7
    5 5 5 6 6 7 7 7 7 7 8 8
    7 7 7 7 7 8 8 8 8 8 8 8
    8 8 8 8 8 8 8 9 9 9 9 9`,
  // satır: kol-bilek puanı 1–8; sütun: boyun-gövde puanı 1–7
  rulaC: `
    1 2 3 3 4 5 5
    2 2 3 4 4 5 5
    3 3 3 4 4 5 6
    3 3 3 4 5 6 6
    4 4 4 5 6 7 7
    4 4 5 6 6 7 7
    5 5 6 6 7 7 7
    5 5 6 7 7 7 7`,
  // satır: gövde 1–5; sütun: boyun 1–3 × bacak 1–4
  rebaA: `
    1 2 3 4 1 2 3 4 3 3 5 6
    2 3 4 5 3 4 5 6 4 5 6 7
    2 4 5 6 4 5 6 7 5 6 7 8
    3 5 6 7 5 6 7 8 6 7 8 9
    4 6 7 8 6 7 8 9 7 8 9 9`,
  // satır: üst kol 1–6; sütun: ön kol 1–2 × bilek 1–3
  rebaB: `
    1 2 2 1 2 3
    1 2 3 2 3 4
    3 4 5 4 5 5
    4 5 5 5 6 7
    6 7 8 7 8 8
    7 8 8 8 9 9`,
  // satır: puan A 1–12; sütun: puan B 1–12
  rebaC: `
    1 1 1 2 3 3 4 5 6 7 7 7
    1 2 2 3 4 4 5 6 6 7 7 8
    2 3 3 3 4 5 6 7 7 8 8 8
    3 4 4 4 5 6 7 8 8 9 9 9
    4 4 4 5 6 7 8 8 9 9 9 9
    6 6 6 7 8 8 9 9 10 10 10 10
    7 7 7 8 9 9 9 10 10 11 11 11
    8 8 8 9 10 10 10 10 10 11 11 11
    9 9 9 10 10 10 11 11 11 12 12 12
    10 10 10 11 11 11 11 12 12 12 12 12
    11 11 11 11 12 12 12 12 12 12 12 12
    12 12 12 12 12 12 12 12 12 12 12 12`,
};

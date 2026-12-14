// Masa dalam SAAT mengikut rakaman asal (audio dijajarkan dengan first_pts=0, sama dengan garis masa video).
export const FPS = 30;
export const W = 1080;
export const H = 1920;

export const CLIP_START = 1.8;
export const CLIP_END = 284.2; // suara Syeikh tamat ~283.5 s
export const LEAD = 2.2;
export const OUTRO = 4.0;
export const TOTAL = Math.round((CLIP_END - CLIP_START + LEAD + OUTRO) * FPS);
export const at = (t: number) => Math.round((t - CLIP_START + LEAD) * FPS);

export const SYEIKH = 'Syeikh Dr. Muhammad Sa‘id Ramadhan al-Buti';

// Terjemahan Bahasa Melayu (rujukan: sari kata asal, diterjemah & dimurnikan).
// *perkataan* = disorot emas.  Masa = bila ayat itu mula diucapkan.
export type Ayat = {t: number; ms: string; kind?: 'quote' | 'allah' | 'hamba' | 'doa'};
export const AYAT: Ayat[] = [
  {t: 1.8, ms: 'Demi Allah…'},
  {t: 3.5, ms: 'Demi Allah, yang tiada Tuhan selain-Nya, sesungguhnya Dia *mencintai kita semua*.'},
  {t: 6.0, ms: 'Demi Allah…'},
  {t: 8.0, ms: 'Demi Allah, yang tiada Tuhan selain-Nya, sesungguhnya Dia *mencintai kita semua*.'},
  {t: 13.0, ms: 'Dia mencintai kita ketika Dia memuliakan kita dengan *nikmat berdiri di hadapan-Nya*.'},
  {t: 25.0, ms: 'Dia mencintai kita, kerana Dia *mengizinkan kita sujud* kepada-Nya.'},
  {t: 30.0, ms: 'Jika kamu tahu bahawa Allah mencintaimu, tidakkah kamu mahu *membalas cinta-Nya* dengan cintamu?'},
  {t: 38.5, ms: 'Tidakkah kamu membalas Dia yang mencintaimu dengan cinta?'},
  {t: 41.5, ms: 'Sepatutnya cinta kepada Allah *meluap-luap* di dalam hatimu.'},
  {t: 46.5, ms: 'Jika cinta kepada Allah telah menguasai hatimu, ia akan *menghalau segala kegelapan* selain-Nya.'},
  {t: 56.5, ms: 'Tiada lagi ruang di hatimu untuk *sesuatu yang lain*.'},
  {t: 61.5, ms: 'Jika begitu… apabila kamu melihat hamba-hamba Allah,'},
  {t: 67.5, ms: 'lalu kamu renungi mereka, kamu akan dapati mereka *lebih baik daripadamu*.'},
  {t: 73.0, ms: 'Jika mereka tidak lebih baik daripadamu hari ini, mungkin mereka *lebih baik daripadamu esok*.'},
  {t: 81.5, ms: 'Antara kebiasaan junjunganku, *Syeikh Ahmad ar-Rifa‘i*:'},
  {t: 86.5, ms: 'Ketika murid-muridnya duduk berkumpul di sekelilingnya, sedang beliau menasihati dan mengajar mereka,'},
  {t: 94.0, ms: 'beliau selalu berhenti lalu berkata:'},
  {t: 97.5, ms: '“Pasti aku akan dihimpunkan bersama *Firaun, Namrud dan Haman* — jika aku merasa hebat dengan diriku.”', kind: 'quote'},
  {t: 109.5, ms: '“Aku Ahmad, si tiada apa-apa, daripada yang tiada apa-apa.”', kind: 'quote'},
  {t: 113.5, ms: '“Aku *bukan apa-apa*…”', kind: 'quote'},
  {t: 115.5, ms: '“Hanya Allah yang telah *meletakkan aku* di kedudukanku sekarang.”', kind: 'quote'},
  {t: 121.0, ms: 'Sikap inilah yang *dituntut daripada kita*,'},
  {t: 123.5, ms: 'terutamanya kita yang melakukan *amar makruf nahi mungkar*.'},
  {t: 131.0, ms: 'Kita *mesti memiliki* sifat ini.'},
  {t: 136.0, ms: 'Siapa kata kepadamu bahawa orang yang duduk mendengar ceramahmu *lebih rendah kedudukannya* di sisi Allah daripadamu?'},
  {t: 146.0, ms: 'Siapa yang berkata begitu?'},
  {t: 148.5, ms: 'Mungkin nanti kamu akan menyaksikan,'},
  {t: 151.0, ms: 'ketika manusia menghadap *Tuhan semesta alam*,'},
  {t: 155.0, ms: 'ramai orang yang dahulu kamu ajar, kamu dakwahi dan kamu serukan amar makruf nahi mungkar,'},
  {t: 163.5, ms: 'rupa-rupanya mereka *lebih baik* daripada dirimu sendiri,'},
  {t: 167.0, ms: 'dan rupa-rupanya mereka menduduki *kedudukan yang lebih tinggi* daripadamu.'},
  {t: 172.0, ms: 'Kemudian… jika kamu melihat orang fasik,'},
  {t: 175.5, ms: 'jika kamu melihat pelaku maksiat,'},
  {t: 178.5, ms: 'siapa tahu, mungkin Allah akan *melimpahkan rahmat-Nya* kepadanya pada hari kiamat,'},
  {t: 185.5, ms: 'lalu mengampunkan dosanya, sebagaimana Dia telah *menutupinya di dunia*?'},
  {t: 190.0, ms: 'Tidakkah kamu pernah mendengar *hadis sahih* daripada Rasulullah ﷺ:'},
  {t: 194.0, ms: 'Akan dihadirkan seorang hamba pada hari kiamat — sekadar contoh daripada berbilion manusia sepertinya.'},
  {t: 202.0, ms: 'Akan dihadirkan seseorang pada hari kiamat… lalu Allah *menghentikannya di hadapan-Nya*.'},
  {t: 207.0, ms: 'Kemudian Allah *menutupinya dengan tabir*.'},
  {t: 209.0, ms: '“Adakah kamu ingat dosa yang kamu lakukan pada hari itu?”', kind: 'allah'},
  {t: 215.0, ms: '“Ya, wahai Tuhanku.”', kind: 'hamba'},
  {t: 217.0, ms: '“Adakah kamu ingat maksiat yang kamu lakukan pada hari itu?”', kind: 'allah'},
  {t: 220.5, ms: '“Ya, wahai Tuhanku.”', kind: 'hamba'},
  {t: 222.5, ms: '“Adakah kamu ingat maksiat yang kamu lakukan pada hari itu?”', kind: 'allah'},
  {t: 226.5, ms: '“Ya, wahai Tuhanku.”', kind: 'hamba'},
  {t: 229.0, ms: '“Sesungguhnya Aku telah *menutupinya untukmu* di dunia,', kind: 'allah'},
  {t: 234.0, ms: 'dan hari ini Aku *mengampunkannya untukmu*.”', kind: 'allah'},
  {t: 238.0, ms: 'Mengapa kita tidak *berakhlak dengan akhlak Allah*?'},
  {t: 243.0, ms: 'Mengapa kita tidak memenuhi hati kita dengan *kasih sayang* kepada hamba-hamba Allah?'},
  {t: 248.5, ms: 'Mengapa tidak kita jadikan kasih sayang ini jalan untuk *menarik orang lain* kepada naungan Allah?'},
  {t: 258.5, ms: 'Nasihat ini aku tujukan pertama sekali *kepada diriku sendiri*, kerana akulah yang paling memerlukannya.'},
  {t: 265.5, ms: 'Kemudian kepada setiap *saudaraku kerana Allah*.'},
  {t: 269.5, ms: 'Aku memohon kepada Allah agar *tidak membiarkan kita dalam kesombongan*.', kind: 'doa'},
  {t: 275.0, ms: 'Dan agar Allah melindungi kita daripada menjadi mangsa *syahwat, nafsu dan keegoan diri*.', kind: 'doa'},
  {t: 282.0, ms: 'Aku katakan ini, dan aku *memohon ampun* kepada Allah Yang Maha Agung.'},
];

export const BAB: {t: number; no: number; tajuk: string; ikon: string}[] = [
  {t: 1.8, no: 1, tajuk: 'Allah Mencintai Kita', ikon: 'hati'},
  {t: 30.0, no: 2, tajuk: 'Balaslah Cinta-Nya', ikon: 'cahaya'},
  {t: 61.5, no: 3, tajuk: 'Mereka Mungkin Lebih Baik', ikon: 'orang'},
  {t: 81.5, no: 4, tajuk: 'Teladan Syeikh ar-Rifa‘i', ikon: 'petik'},
  {t: 121.0, no: 5, tajuk: 'Pesanan Untuk Pendakwah', ikon: 'mimbar'},
  {t: 172.0, no: 6, tajuk: 'Rahmat & Tabir Allah', ikon: 'tabir'},
  {t: 238.0, no: 7, tajuk: 'Berakhlak Dengan Akhlak Allah', ikon: 'hati'},
  {t: 258.5, no: 8, tajuk: 'Nasihat & Doa', ikon: 'doa'},
];

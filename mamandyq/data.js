// Scene timing (seconds within a scene) and on-screen copy. ?set=2 selects the second set of professions, ?set=3 the parents video.
export const SET=+(new URLSearchParams(location.search).get('set')||1);
const TWO=SET>1;
export const LEN=TWO?15:10, OUT=6;
export const W0=TWO?5.8:4, W1=TWO?7.7:5.9;     // walk start and end
export const HOPE=SET==3?2.5:TWO?2.9:2.05;                // how long the doll looks to the light before it cheers
export const THANKS=SET==3?11.1:TWO?12.1:99;   // closing thank-you line
export const FOLLOW=12.9;                      // follow button (parents video)
const ONE=[
 {id:'police', a:['Полицей','қаншама ұйқысыз түн,\nқауіпті қызмет…'], b:'…енді құрметті\nзейнет',      tag:'ҚЫЗМЕТ'},
 {id:'doctor', a:['Дәрігер','тәулік бойы кезекшілік,\nқұтқарылған өмірлер…'], b:'…енді өзі де\nдемалады', tag:'КЕЗЕКШІЛІК'},
 {id:'teacher',a:['Мұғалім','таудай дәптер,\nмыңдаған шәкірт…'],        b:'…алғыс арқалап\nзейнетке', tag:'МЕКТЕП'},
 {id:'builder',a:['Құрылысшы','аптап ыстық, аяз,\nауыр жүк…'],         b:'…енді теңізге,\nдемалысқа!', tag:'ҚҰРЫЛЫС'},
 {id:'chef',   a:['Аспаз','таңнан кешке дейін\nыстық пештің жанында…'],  b:'…енді балық\nаулайды!',     tag:'АСҮЙ'},
];
const SECOND=[
 {id:'driver', a:['Жүргізуші','таң атпай рөлде,\nұзақ жол, қарлы боран…'], b:'…енді асығатын\nжері жоқ', tag:'РЕЙС'},
 {id:'fire',   a:['Өрт сөндіруші','жалын мен түтін ішінде\nөзгенің өмірі үшін…'], b:'…енді тауға,\nтаза ауаға!', tag:'ӨРТ СӨНДІРУ'},
 {id:'nurse',  a:['Медбике','түнгі кезек,\nтынымсыз жүгіріс…'], b:'…енді өзіне\nуақыт бөледі', tag:'НАУҚАСТАР'},
 {id:'miner',  a:['Шахтер','жер қойнауы, қараңғылық,\nауыр еңбек…'], b:'…енді күн\nшуағында', tag:'ШАХТА'},
 {id:'army',   a:['Әскери қызметкер','отбасынан жырақта,\nаязда да, аптапта да…'], b:'…енді отбасына\nоралды', tag:'ӘСКЕР'},
];
export const FAMILY={id:'family',tag:'БАЛАЛЫҚ',a:['Әке мен ана','өзі кимей кигізді,\nөзі жемей жегізді…'],b:'…бала ержетті,\nенді өзі тірек',thanks:'Рақмет, әке!\nРақмет, ана!',end:'ата-анаңа<br>жібер'};
export const JOBS=[0,ONE,SECOND,[]][SET];

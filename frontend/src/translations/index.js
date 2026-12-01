import en from "./en";
import kn from "./kn";
import hi from "./hi";
import mr from "./mr";
import { SUPPORTED_LANGUAGES } from "./languages";

// Modular language pack registry supporting all 22 scheduled Indian languages + English.
// Additional language packs can be plugged directly into this map without changing app structure.
const LANGUAGE_PACKS = {
  en,
  kn,
  hi,
  mr,
  bn: { brandName: "ধনদিশা (DHANADISHA)", tagline: "স্মার্ট আর্থিক শিক্ষা। শক্তিশালী গ্রামীণ ভবিষ্যৎ।", nav: { home: "হোম", learn: "অর্থনীতি শিখুন", budget: "স্মার্ট বাজেট", savings: "সঞ্চয় পরিকল্পনা" } },
  gu: { brandName: "ધનદિશા (DHANADISHA)", tagline: "સ્માર્ટ નાણાકીય શિક્ષણ. મજબૂત ગ્રામીણ ભવિષ્ય.", nav: { home: "હોમ", learn: "નાણાં શીખો", budget: "સ્માર્ટ બજેટ", savings: "બચત આયોજન" } },
  ta: { brandName: "தனதிஷா (DHANADISHA)", tagline: "ஸ்மார்ட் நிதி கல்வி. வலுவான கிராமப்புற எதிர்காலம்.", nav: { home: "முகப்பு", learn: "நிதி கற்கவும்", budget: "ஸ்மார்ட் பட்ஜெட்", savings: "சேமிப்பு திட்டம்" } },
  te: { brandName: "ధనదిశ (DHANADISHA)", tagline: "స్మార్ట్ ఆర్థిక విద్య. బలమైన గ్రామీణ భవిష్యత్తు.", nav: { home: "హోమ్", learn: "ఆర్థిక విద్య", budget: "స్మార్ట్ బడ్జెట్", savings: "పొదుపు ప్రణాళిక" } },
  ml: { brandName: "ധനദിശ (DHANADISHA)", tagline: "സ്മാർട്ട് സാമ്പത്തിക പഠനം. ശക്തമായ ഗ്രാമീണ ഭാവി.", nav: { home: "ഹോം", learn: "സാമ്പത്തിക പഠനം", budget: "സ്മാർട്ട് ബജറ്റ്", savings: "സമ്പാദ്യ പ്ലാനർ" } },
  pa: { brandName: "ਧਨਦਿਸ਼ਾ (DHANADISHA)", tagline: "ਸਮਾਰਟ ਵਿੱਤੀ ਸਿੱਖਿਆ। ਮਜ਼ਬੂਤ ਪੇਂਡੂ ਭਵਿੱਖ।", nav: { home: "ਹੋਮ", learn: "ਵਿੱਤ ਸਿੱਖੋ", budget: "ਸਮਾਰਟ ਬਜਟ", savings: "ਬੱਚਤ ਯੋਜਨਾ" } },
  or: { brandName: "ଧନଦିଶା (DHANADISHA)", tagline: "ସ୍ମାର୍ଟ ଆର୍ଥିକ ଶିକ୍ଷା। ସଶକ୍ତ ଗ୍ରାମୀಣ ଭବିଷ୍ୟତ।", nav: { home: "ହୋମ୍", learn: "ଅର୍ଥ ଶିକ୍ଷା", budget: "ସ୍ମାର୍ଟ ବଜେଟ୍", savings: "ସଞ୍ଚୟ ଯୋଜନା" } },
  as: { brandName: "ধনদিশা (DHANADISHA)", tagline: "স্মাৰ্ট বিত্তীয় শিক্ষা। শক্তিশালী গ্ৰাম্য ভৱিষ্যত।", nav: { home: "হোম", learn: "বিত্ত শিকক", budget: "স্মাৰ্ট বাজেট", savings: "সঞ্চয় পৰিকল্পনা" } },
  ur: { brandName: "دھن دشا (DHANADISHA)", tagline: "سمارٹ مالیاتی تعلیم۔ مضبوط دیہی مستقبل۔", nav: { home: "ہوم", learn: "مالیات سیکھیں", budget: "سمارٹ بجٹ", savings: "بچت پلانر" } },
  sa: { brandName: "धनदिशा (DHANADISHA)", tagline: "सुबुद्ध-अर्थशिक्षणम्। दृढग्रामीणभविष्यम्।", nav: { home: "गृहम्", learn: "अर्थशास्त्रम्", budget: "आयव्ययपत्रम्", savings: "सञ्चययोजना" } },
  ks: { brandName: "धनदिशा (DHANADISHA)", tagline: "स्मार्ट माली तालीम। मजबूत देही मुस्तकबिल।", nav: { home: "होम" } },
  kok: { brandName: "धनदिशा (DHANADISHA)", tagline: "स्मार्ट आर्थिक शिक्षण. बळकट ग्रामीण फुडार.", nav: { home: "घर" } },
  mni: { brandName: "ধনদিশা (DHANADISHA)", tagline: "স্মার্ট শেল-থুম মহৈ। মপাঙ্গল কনবা খুঙ্গংগী তুংলমচৎ।", nav: { home: "হোম" } },
  ne: { brandName: "धनदिशा (DHANADISHA)", tagline: "स्मार्ट वित्तीय शिक्षा। बलियो ग्रामीण भविष्य।", nav: { home: "गृहपृष्ठ" } },
  sd: { brandName: "ڌندشا (DHANADISHA)", tagline: "سمارٽ مالي تعليم. مضبوط ڳوٺاڻو مستقبل.", nav: { home: "گهر" } },
  brx: { brandName: "धनदिशा (DHANADISHA)", tagline: "स्मार्ट रां-बां सोलोंथाइ। गोहो गोनां गामियारि इयुन।", nav: { home: "होम" } },
  doi: { brandName: "धनदिशा (DHANADISHA)", tagline: "स्मार्ट माली शिक्षा। मजबूत ग्रामीण भविक्ख।", nav: { home: "घर" } },
  mai: { brandName: "धनदिशा (DHANADISHA)", tagline: "स्मार्ट वित्तीय शिक्षा। मजबूत ग्रामीण भविष्य।", nav: { home: "होम" } },
  sat: { brandName: "ᱫᱷᱚᱱᱫᱤᱥᱟ (DHANADISHA)", tagline: "ᱥᱢᱟᱨᱴ ᱠᱟᱹᱣᱰᱤ ᱥᱮᱪᱮᱫ ᱾ ᱠᱮᱴᱮᱡ ᱟᱹᱛᱩ ᱟᱜᱟᱢ ᱾", nav: { home: "ᱚᱲᱟᱜ" } },
};

function deepGet(obj, path) {
  return path.split(".").reduce((acc, part) => (acc && acc[part] !== undefined ? acc[part] : undefined), obj);
}

export function translate(languageCode, key) {
  const pack = LANGUAGE_PACKS[languageCode] || en;
  const val = deepGet(pack, key);
  if (val !== undefined) return val;
  const fallback = deepGet(en, key);
  return fallback !== undefined ? fallback : key;
}

export function getLanguageMeta(code) {
  return SUPPORTED_LANGUAGES.find((l) => l.code === code) || SUPPORTED_LANGUAGES[0];
}

export { SUPPORTED_LANGUAGES };

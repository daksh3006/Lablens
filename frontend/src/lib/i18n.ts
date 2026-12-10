import type { LanguageCode } from "@/types/lablens";

export interface UIStrings {
  privateSession: string;
  home: string;
  privacySafety: string;
  deleteMyData: string;
  deleting: string;
  dataDeleted: string;
  singleReport: string;
  compareDates: string;
  heroPill: string;
  heroTitleStart: string;
  heroTitleAccent: string;
  heroSubtitle: string;
  tabUpload: string;
  tabManual: string;
  tabPaste: string;
  tryDemo: string;
  analyzingTitle: string;
  step1: string;
  step2: string;
  step3: string;
  dropTitle: string;
  dropSub: string;
  colTestName: string;
  colResult: string;
  colUnit: string;
  colRange: string;
  addRow: string;
  explainManual: string;
  pastePlaceholder: string;
  insertSample: string;
  explainPasted: string;
  pillar1Title: string;
  pillar1Desc: string;
  pillar2Title: string;
  pillar2Desc: string;
  pillar3Title: string;
  pillar3Desc: string;
  sampleReportBadge: string;
  sessionReportBadge: string;
  listen: string;
  stopAudio: string;
  exportTxt: string;
  printPdf: string;
  analyzeAnother: string;
  overviewTitle: string;
  guardrailVerified: string;
  safeTemplate: string;
  medicalDisclaimer: string;
  rangeCheckTitle: string;
  testsLabel: string;
  withinShort: string;
  aboveShort: string;
  belowShort: string;
  verifyShort: string;
  questionsTitle: string;
  copyQuestions: string;
  copied: string;
  breakdownTitle: string;
  filterAll: string;
  filterOutside: string;
  filterWithin: string;
  filterVerify: string;
  noTestsMatch: string;
  flagWithin: string;
  flagAbove: string;
  flagBelow: string;
  flagUnknown: string;
  flagVerify: string;
  labFlagLabel: string;
  sourceLineLabel: string;
  refLabel: string;
  notListed: string;
  lowerLabel: string;
  bandLabel: string;
  higherLabel: string;
  whatMeasures: string;
  whyOrdered: string;
  clinicianReviewed: string;
  pendingReview: string;
  noCuratedFallback: string;
  compareTitleStart: string;
  compareTitleAccent: string;
  compareSubtitle: string;
  compareInputsTitle: string;
  trySampleCompare: string;
  earlierLabelPlaceholder: string;
  recentLabelPlaceholder: string;
  uploadOptional: string;
  pasteEarlierPlaceholder: string;
  pasteRecentPlaceholder: string;
  compareBtn: string;
  compareOverviewTitle: string;
  matchedLabel: string;
  compareAnother: string;
  skippedUnitMismatch: string;
  compareDisclaimer: string;
  compareQuestionsTitle: string;
  translatingBanner: string;
  privacyTitle: string;
  privacySessionTitle: string;
  privacyAiTitle: string;
  privacyAnalyticsTitle: string;
  privacyGuardrailTitle: string;
}

export const UI_STRINGS: Record<LanguageCode, UIStrings> = {
  en: {
    privateSession: "Private Session",
    home: "Home",
    privacySafety: "Privacy & Safety",
    deleteMyData: "Delete my data now",
    deleting: "Deleting...",
    dataDeleted: "Data deleted",
    singleReport: "Single Report",
    compareDates: "Compare Two Dates",
    heroPill: "Session-only · Auto-deletes in 24h · No diagnosis or tracking",
    heroTitleStart: "Understand your lab report,",
    heroTitleAccent: "calmly and clearly.",
    heroSubtitle:
      "Upload a PDF or photo, enter values manually, or paste lab lines. Every value is checked deterministically against reference ranges.",
    tabUpload: "Upload PDF / Photo",
    tabManual: "Manual Entry",
    tabPaste: "Paste Text",
    tryDemo: "Try Demo",
    analyzingTitle: "Reviewing your report carefully...",
    step1: "Extracting lab values securely",
    step2: "Comparing against your report's reference ranges in code",
    step3: "Generating calm summary & doctor questions via safety guardrail",
    dropTitle: "Drop your lab report here, or click to browse",
    dropSub: "Supports PDF, PNG, JPG, WEBP up to 15 MB · Encrypted & auto-purged after 24 hours",
    colTestName: "Test Name",
    colResult: "Result",
    colUnit: "Unit",
    colRange: "Reference Range",
    addRow: "Add another test",
    explainManual: "Explain Entered Values",
    pastePlaceholder: "Paste lab lines, e.g. Hemoglobin: 11.4 g/dL (12.0 - 15.5)",
    insertSample: "Insert sample text",
    explainPasted: "Explain Pasted Results",
    pillar1Title: "Deterministic Range Checks",
    pillar1Desc:
      "High, low, and normal flags are computed strictly in code against your lab's numbers—never guessed by AI.",
    pillar2Title: "Curated + Guarded Explanations",
    pillar2Desc:
      "Descriptions come from our structured knowledge base, with an output safety filter blocking diagnosis or drug advice.",
    pillar3Title: "Ephemeral by Default",
    pillar3Desc:
      "No account required. Delete your report and parsed data in one click anytime, or let it auto-expire in 24 hours.",
    sampleReportBadge: "Interactive Sample Report",
    sessionReportBadge: "Your Session Report",
    listen: "Listen",
    stopAudio: "Stop Audio",
    exportTxt: "Export .txt",
    printPdf: "Print / PDF",
    analyzeAnother: "Analyze another",
    overviewTitle: "Plain-Language Overview",
    guardrailVerified: "Automated safety check",
    safeTemplate: "Verified Safe Template",
    medicalDisclaimer:
      "Medical Disclaimer: Informational only—not a medical diagnosis or treatment advice. Always discuss your results with a qualified healthcare professional.",
    rangeCheckTitle: "Deterministic Range Check",
    testsLabel: "tests",
    withinShort: "Within",
    aboveShort: "Above",
    belowShort: "Below",
    verifyShort: "Verify",
    questionsTitle: "Helpful Questions for Your Doctor Visit",
    copyQuestions: "Copy questions",
    copied: "Copied!",
    breakdownTitle: "Individual Test Breakdown",
    filterAll: "All",
    filterOutside: "Outside Range",
    filterWithin: "Within Range",
    filterVerify: "Please Verify",
    noTestsMatch: "No tests match this filter.",
    flagWithin: "Within Range",
    flagAbove: "Above Range",
    flagBelow: "Below Range",
    flagUnknown: "Range Not Listed",
    flagVerify: "Please Verify",
    labFlagLabel: "Lab flag:",
    sourceLineLabel: "Extracted line:",
    refLabel: "Ref:",
    notListed: "Not listed",
    lowerLabel: "Lower",
    bandLabel: "Lab Reference Band",
    higherLabel: "Higher",
    whatMeasures: "What this measures",
    whyOrdered: "Why ordered:",
    clinicianReviewed: "Clinician reviewed",
    pendingReview: "Educational draft · Pending clinician review",
    noCuratedFallback:
      "This test was parsed from your report, but a curated description isn't in our library yet. Ask your clinician how this marker fits into your panel.",
    compareTitleStart: "Compare two reports",
    compareTitleAccent: "across dates.",
    compareSubtitle:
      "Upload or paste two reports from different dates. LabLens matches tests only when both test names and units align.",
    compareInputsTitle: "Side-by-side Report Inputs",
    trySampleCompare: "Try Sample Comparison",
    earlierLabelPlaceholder: "Earlier date label (e.g. Jan 2026)",
    recentLabelPlaceholder: "Recent date label (e.g. Apr 2026)",
    uploadOptional: "Upload PDF / photo (optional)",
    pasteEarlierPlaceholder: "Or paste earlier report lines...",
    pasteRecentPlaceholder: "Or paste recent report lines...",
    compareBtn: "Compare Reports",
    compareOverviewTitle: "Comparison Overview",
    matchedLabel: "matched",
    compareAnother: "Compare another pair",
    skippedUnitMismatch: "Skipped due to differing units:",
    compareDisclaimer:
      "Medical Disclaimer: Informational only—discuss lab trends with a qualified healthcare professional.",
    compareQuestionsTitle: "Questions About These Trends",
    translatingBanner: "Translating summary and test explanations...",
    privacyTitle: "Privacy & Safety Architecture",
    privacySessionTitle: "Session-Only Mode",
    privacyAiTitle: "AI & Data Extraction Handling",
    privacyAnalyticsTitle: "Zero Third-Party Analytics & No PII in Logs",
    privacyGuardrailTitle: "Clinical Guardrails & Compliance Readiness",
  },
  hi: {
    privateSession: "निजी सत्र",
    home: "होम",
    privacySafety: "गोपनीयता और सुरक्षा",
    deleteMyData: "मेरा डेटा अभी हटाएं",
    deleting: "हटाया जा रहा है...",
    dataDeleted: "डेटा हटा दिया गया",
    singleReport: "एक रिपोर्ट",
    compareDates: "दो तारीखों की तुलना",
    heroPill: "केवल सत्र-आधारित · 24 घंटे में स्वतः नष्ट · कोई निदान या ट्रैकिंग नहीं",
    heroTitleStart: "अपनी लैब रिपोर्ट को समझें,",
    heroTitleAccent: "शांति और स्पष्टता के साथ।",
    heroSubtitle:
      "PDF या फोटो अपलोड करें, मान स्वयं दर्ज करें, या रिपोर्ट टेक्स्ट पेस्ट करें। हर मान की जाँच कोड द्वारा संदर्भ सीमा से की जाती है।",
    tabUpload: "PDF / फोटो अपलोड",
    tabManual: "मैन्युअल प्रविष्टि",
    tabPaste: "टेक्स्ट पेस्ट करें",
    tryDemo: "डेमो देखें",
    analyzingTitle: "आपकी रिपोर्ट की सावधानीपूर्वक समीक्षा हो रही है...",
    step1: "लैब मान सुरक्षित रूप से निकाले जा रहे हैं",
    step2: "कोड द्वारा रिपोर्ट की संदर्भ सीमा से तुलना हो रही है",
    step3: "सुरक्षा फ़िल्टर के साथ सरल सारांश और डॉक्टर के लिए प्रश्न तैयार हो रहे हैं",
    dropTitle: "अपनी लैब रिपोर्ट यहाँ छोड़ें, या चुनने के लिए क्लिक करें",
    dropSub: "15 MB तक PDF, PNG, JPG, WEBP समर्थित · एन्क्रिप्टेड और 24 घंटे में स्वतः नष्ट",
    colTestName: "जांच का नाम",
    colResult: "परिणाम",
    colUnit: "इकाई",
    colRange: "संदर्भ सीमा",
    addRow: "एक और जांच जोड़ें",
    explainManual: "दर्ज मान समझाएं",
    pastePlaceholder: "लैब पंक्तियाँ पेस्ट करें, जैसे Hemoglobin: 11.4 g/dL (12.0 - 15.5)",
    insertSample: "नमूना टेक्स्ट डालें",
    explainPasted: "पेस्ट किए गए परिणाम समझाएं",
    pillar1Title: "सटीक कोड-आधारित जाँच",
    pillar1Desc:
      "ऊँचे, कम और सामान्य चिह्न सीधे कोड में आपकी लैब की संख्याओं से तय होते हैं—AI से अनुमान नहीं लगाया जाता।",
    pillar2Title: "क्यूरेटेड + सुरक्षित व्याख्या",
    pillar2Desc:
      "विवरण हमारे संरचित ज्ञानकोश से आते हैं, और सुरक्षा फ़िल्टर निदान या दवा सलाह को रोकता है।",
    pillar3Title: "डिफ़ॉल्ट रूप से अस्थायी",
    pillar3Desc:
      "किसी खाते की आवश्यकता नहीं। एक क्लिक में डेटा तुरंत हटाएं या 24 घंटे में स्वतः हटने दें।",
    sampleReportBadge: "इंटरैक्टिव नमूना रिपोर्ट",
    sessionReportBadge: "आपकी सत्र रिपोर्ट",
    listen: "सुनें",
    stopAudio: "ऑडियो रोकें",
    exportTxt: ".txt डाउनलोड",
    printPdf: "प्रिंट / PDF",
    analyzeAnother: "दूसरी रिपोर्ट जांचें",
    overviewTitle: "सरल भाषा में सारांश",
    guardrailVerified: "स्वचालित सुरक्षा जाँच",
    safeTemplate: "सत्यापित सुरक्षित टेम्पलेट",
    medicalDisclaimer:
      "चिकित्सा अस्वीकरण: यह केवल जानकारी के लिए है—चिकित्सा निदान या उपचार सलाह नहीं है। अपने परिणामों पर हमेशा योग्य डॉक्टर से चर्चा करें।",
    rangeCheckTitle: "सीमा जाँच परिणाम",
    testsLabel: "जांचें",
    withinShort: "सीमा में",
    aboveShort: "ऊपर",
    belowShort: "नीचे",
    verifyShort: "जांचें",
    questionsTitle: "डॉक्टर से पूछने योग्य प्रश्न",
    copyQuestions: "प्रश्न कॉपी करें",
    copied: "कॉपी हो गया!",
    breakdownTitle: "प्रत्येक जांच का विवरण",
    filterAll: "सभी",
    filterOutside: "सीमा से बाहर",
    filterWithin: "सीमा के भीतर",
    filterVerify: "कृपया जांचें",
    noTestsMatch: "इस फ़िल्टर से कोई जांच मेल नहीं खाती।",
    flagWithin: "सीमा के भीतर",
    flagAbove: "सीमा से ऊपर",
    flagBelow: "सीमा से नीचे",
    flagUnknown: "सीमा दर्ज नहीं",
    flagVerify: "कृपया जांचें",
    labFlagLabel: "लैब चिह्न:",
    sourceLineLabel: "पढ़ी गई पंक्ति:",
    refLabel: "संदर्भ:",
    notListed: "उपलब्ध नहीं",
    lowerLabel: "कम",
    bandLabel: "लैब संदर्भ सीमा",
    higherLabel: "अधिक",
    whatMeasures: "यह क्या मापता है",
    whyOrdered: "क्यों किया जाता है:",
    clinicianReviewed: "चिकित्सक द्वारा समीक्षित",
    pendingReview: "शैक्षिक मसौदा · चिकित्सक समीक्षा लंबित",
    noCuratedFallback:
      "यह जांच आपकी रिपोर्ट से पढ़ी गई है, लेकिन इसका विवरण अभी लाइब्रेरी में नहीं है। अपने डॉक्टर से इसके बारे में पूछें।",
    compareTitleStart: "दो रिपोर्टों की तुलना",
    compareTitleAccent: "अलग-अलग तारीखों पर।",
    compareSubtitle:
      "अलग तारीखों की दो रिपोर्ट अपलोड या पेस्ट करें। केवल समान नाम और इकाई वाली जांचों की तुलना की जाती है।",
    compareInputsTitle: "दोनों रिपोर्ट इनपुट",
    trySampleCompare: "नमूना तुलना देखें",
    earlierLabelPlaceholder: "पुरानी तारीख (जैसे Jan 2026)",
    recentLabelPlaceholder: "नई तारीख (जैसे Apr 2026)",
    uploadOptional: "PDF / फोटो अपलोड (वैकल्पिक)",
    pasteEarlierPlaceholder: "या पुरानी रिपोर्ट पेस्ट करें...",
    pasteRecentPlaceholder: "या नई रिपोर्ट पेस्ट करें...",
    compareBtn: "रिपोर्ट तुलना करें",
    compareOverviewTitle: "तुलना सारांश",
    matchedLabel: "मेल खाती जांचें",
    compareAnother: "नई तुलना करें",
    skippedUnitMismatch: "अलग इकाई के कारण छोड़ी गई जांचें:",
    compareDisclaimer:
      "चिकित्सा अस्वीकरण: केवल जानकारी के लिए—इन बदलावों पर अपने डॉक्टर से चर्चा करें।",
    compareQuestionsTitle: "इन बदलावों पर डॉक्टर से पूछने के प्रश्न",
    translatingBanner: "सारांश और जांच विवरण का अनुवाद हो रहा है...",
    privacyTitle: "गोपनीयता और सुरक्षा संरचना",
    privacySessionTitle: "केवल सत्र मोड",
    privacyAiTitle: "AI और डेटा निष्कर्षण प्रबंधन",
    privacyAnalyticsTitle: "कोई थर्ड-पार्टी ट्रैकिंग नहीं और लॉग में PII नहीं",
    privacyGuardrailTitle: "क्लिनिकल सुरक्षा और अनुपालन",
  },
  gu: {
    privateSession: "ખાનગી સત્ર",
    home: "હોમ",
    privacySafety: "ગોપનીયતા અને સુરક્ષા",
    deleteMyData: "મારો ડેટા હમણાં જ કાઢો",
    deleting: "કાઢી રહ્યા છીએ...",
    dataDeleted: "ડેટા કાઢી નાખ્યો",
    singleReport: "એક રિપોર્ટ",
    compareDates: "બે તારીખોની સરખામણી",
    heroPill: "ફક્ત સત્ર પૂરતું · 24 કલાકમાં આપમેળે નાશ · કોઈ નિદાન કે ટ્રેકિંગ નહીં",
    heroTitleStart: "તમારી લેબ રિપોર્ટ સમજો,",
    heroTitleAccent: "શાંતિ અને સ્પષ્ટતા સાથે.",
    heroSubtitle:
      "PDF અથવા ફોટો અપલોડ કરો, મૂલ્યો જાતે દાખલ કરો, અથવા ટેક્સ્ટ પેસ્ટ કરો. દરેક મૂલ્યની તપાસ કોડ દ્વારા સંદર્ભ મર્યાદા સાથે થાય છે.",
    tabUpload: "PDF / ફોટો અપલોડ",
    tabManual: "મેન્યુઅલ એન્ટ્રી",
    tabPaste: "ટેક્સ્ટ પેસ્ટ કરો",
    tryDemo: "ડેમો જુઓ",
    analyzingTitle: "તમારી રિપોર્ટ કાળજીપૂર્વક તપાસી રહ્યા છીએ...",
    step1: "લેબ મૂલ્યો સુરક્ષિત રીતે વાંચી રહ્યા છીએ",
    step2: "કોડ દ્વારા રિપોર્ટની સંદર્ભ મર્યાદા સાથે સરખામણી થઈ રહી છે",
    step3: "સુરક્ષા ફિલ્ટર સાથે સરળ સારાંશ અને ડૉક્ટર માટેના પ્રશ્નો તૈયાર થઈ રહ્યા છે",
    dropTitle: "તમારી લેબ રિપોર્ટ અહીં મૂકો, અથવા પસંદ કરવા ક્લિક કરો",
    dropSub: "15 MB સુધી PDF, PNG, JPG, WEBP સપોર્ટેડ · એન્ક્રિપ્ટેડ અને 24 કલાકમાં આપમેળે નાશ",
    colTestName: "ટેસ્ટનું નામ",
    colResult: "પરિણામ",
    colUnit: "એકમ",
    colRange: "સંદર્ભ મર્યાદા",
    addRow: "બીજો ટેસ્ટ ઉમેરો",
    explainManual: "દાખલ કરેલા મૂલ્યો સમજાવો",
    pastePlaceholder: "લેબ લાઇન પેસ્ટ કરો, દા.ત. Hemoglobin: 11.4 g/dL (12.0 - 15.5)",
    insertSample: "નમૂના ટેક્સ્ટ મૂકો",
    explainPasted: "પેસ્ટ કરેલા પરિણામો સમજાવો",
    pillar1Title: "ચોક્કસ કોડ-આધારિત તપાસ",
    pillar1Desc:
      "ઊંચા, નીચા અને સામાન્ય ચિહ્નો સીધા કોડમાં લેબની સંખ્યાઓ પરથી નક્કી થાય છે—AI દ્વારા અંદાજ નહીં.",
    pillar2Title: "સંપાદિત + સુરક્ષિત સમજૂતી",
    pillar2Desc:
      "માહિતી અમારા જ્ઞાનકોશમાંથી આવે છે, અને સુરક્ષા ફિલ્ટર નિદાન કે દવાની સલાહને રોકે છે.",
    pillar3Title: "ડિફોલ્ટ રૂપે અસ્થાયી",
    pillar3Desc:
      "કોઈ એકાઉન્ટ જરૂરી નથી. એક ક્લિકમાં ડેટા તરત કાઢો અથવા 24 કલાકમાં આપમેળે નાશ થવા દો.",
    sampleReportBadge: "ઇન્ટરેક્ટિવ નમૂના રિપોર્ટ",
    sessionReportBadge: "તમારો સત્ર રિપોર્ટ",
    listen: "સાંભળો",
    stopAudio: "ઓડિયો બંધ કરો",
    exportTxt: ".txt ડાઉનલોડ",
    printPdf: "પ્રિન્ટ / PDF",
    analyzeAnother: "બીજો રિપોર્ટ તપાસો",
    overviewTitle: "સરળ ભાષામાં સારાંશ",
    guardrailVerified: "સ્વચાલિત સુરક્ષા તપાસ",
    safeTemplate: "સુરક્ષિત ટેમ્પલેટ",
    medicalDisclaimer:
      "તબીબી અસ્વીકરણ: આ ફક્ત માહિતી માટે છે—તબીબી નિદાન કે સારવારની સલાહ નથી. તમારા પરિણામો અંગે હંમેશા યોગ્ય ડૉક્ટર સાથે ચર્ચા કરો.",
    rangeCheckTitle: "મર્યાદા તપાસ પરિણામ",
    testsLabel: "ટેસ્ટ",
    withinShort: "મર્યાદામાં",
    aboveShort: "ઉપર",
    belowShort: "નીચે",
    verifyShort: "ચકાસો",
    questionsTitle: "ડૉક્ટરને પૂછવા માટેના ઉપયોગી પ્રશ્નો",
    copyQuestions: "પ્રશ્નો કોપી કરો",
    copied: "કોપી થઈ ગયું!",
    breakdownTitle: "દરેક ટેસ્ટની વિગત",
    filterAll: "બધા",
    filterOutside: "મર્યાદા બહાર",
    filterWithin: "મર્યાદા અંદર",
    filterVerify: "કૃપા કરીને ચકાસો",
    noTestsMatch: "આ ફિલ્ટર સાથે કોઈ ટેસ્ટ મળતો નથી.",
    flagWithin: "મર્યાદામાં",
    flagAbove: "મર્યાદાથી ઉપર",
    flagBelow: "મર્યાદાથી નીચે",
    flagUnknown: "મર્યાદા ઉપલબ્ધ નથી",
    flagVerify: "કૃપા કરીને ચકાસો",
    labFlagLabel: "લેબ ચિહ્ન:",
    sourceLineLabel: "વાંચેલી લાઇન:",
    refLabel: "સંદર્ભ:",
    notListed: "ઉપલબ્ધ નથી",
    lowerLabel: "ઓછું",
    bandLabel: "લેબ સંદર્ભ મર્યાદા",
    higherLabel: "વધુ",
    whatMeasures: "આ શું માપે છે",
    whyOrdered: "કેમ કરવામાં આવે છે:",
    clinicianReviewed: "તબીબ દ્વારા સમીક્ષિત",
    pendingReview: "શૈક્ષણિક ડ્રાફ્ટ · તબીબી સમીક્ષા બાકી",
    noCuratedFallback:
      "આ ટેસ્ટ તમારી રિપોર્ટમાંથી વાંચવામાં આવ્યો છે, પરંતુ તેની વિગત હજુ લાઇબ્રેરીમાં નથી. તમારા ડૉક્ટરને પૂછો.",
    compareTitleStart: "બે રિપોર્ટની સરખામણી",
    compareTitleAccent: "અલગ તારીખો પર.",
    compareSubtitle:
      "અલગ તારીખોની બે રિપોર્ટ અપલોડ કે પેસ્ટ કરો. સમાન નામ અને એકમ ધરાવતા ટેસ્ટની જ સરખામણી થાય છે.",
    compareInputsTitle: "બંને રિપોર્ટ ઇનપુટ",
    trySampleCompare: "નમૂના સરખામણી જુઓ",
    earlierLabelPlaceholder: "જૂની તારીખ (દા.ત. Jan 2026)",
    recentLabelPlaceholder: "નવી તારીખ (દા.ત. Apr 2026)",
    uploadOptional: "PDF / ફોટો અપલોડ (વૈકલ્પિક)",
    pasteEarlierPlaceholder: "અથવા જૂની રિપોર્ટ પેસ્ટ કરો...",
    pasteRecentPlaceholder: "અથવા નવી રિપોર્ટ પેસ્ટ કરો...",
    compareBtn: "રિપોર્ટ સરખાવો",
    compareOverviewTitle: "સરખામણી સારાંશ",
    matchedLabel: "મેળ ખાતા ટેસ્ટ",
    compareAnother: "બીજી સરખામણી કરો",
    skippedUnitMismatch: "અલગ એકમને કારણે છોડેલા ટેસ્ટ:",
    compareDisclaimer:
      "તબીબી અસ્વીકરણ: ફક્ત માહિતી માટે—આ ફેરફારો વિશે તમારા ડૉક્ટર સાથે ચર્ચા કરો.",
    compareQuestionsTitle: "આ ફેરફારો વિશે ડૉક્ટરને પૂછવાના પ્રશ્નો",
    translatingBanner: "સારાંશ અને ટેસ્ટ વિગતોનો અનુવાદ થઈ રહ્યો છે...",
    privacyTitle: "ગોપનીયતા અને સુરક્ષા વ્યવસ્થા",
    privacySessionTitle: "ફક્ત સત્ર મોડ",
    privacyAiTitle: "AI અને ડેટા નિષ્કર્ષણ વ્યવસ્થા",
    privacyAnalyticsTitle: "કોઈ થર્ડ-પાર્ટી ટ્રેકિંગ નહીં અને લોગમાં PII નહીં",
    privacyGuardrailTitle: "ક્લિનિકલ સુરક્ષા અને અનુપાલન",
  },
  es: {
    privateSession: "Sesión Privada",
    home: "Inicio",
    privacySafety: "Privacidad y Seguridad",
    deleteMyData: "Eliminar mis datos ahora",
    deleting: "Eliminando...",
    dataDeleted: "Datos eliminados",
    singleReport: "Un Informe",
    compareDates: "Comparar Dos Fechas",
    heroPill: "Solo sesión · Se borra en 24h · Sin diagnósticos ni rastreo",
    heroTitleStart: "Comprende tu análisis,",
    heroTitleAccent: "con calma y claridad.",
    heroSubtitle:
      "Sube un PDF o foto, ingresa valores manualmente o pega líneas del informe. Cada valor se verifica por código frente a su rango de referencia.",
    tabUpload: "Subir PDF / Foto",
    tabManual: "Entrada Manual",
    tabPaste: "Pegar Texto",
    tryDemo: "Probar Demo",
    analyzingTitle: "Revisando tu informe cuidadosamente...",
    step1: "Extrayendo valores de forma segura",
    step2: "Comparando en código con los rangos de referencia del informe",
    step3: "Generando resumen claro y preguntas para tu médico con filtro de seguridad",
    dropTitle: "Suelta tu informe aquí o haz clic para elegir",
    dropSub: "Compatible con PDF, PNG, JPG, WEBP hasta 15 MB · Cifrado y borrado automático en 24h",
    colTestName: "Nombre de prueba",
    colResult: "Resultado",
    colUnit: "Unidad",
    colRange: "Rango de referencia",
    addRow: "Añadir otra prueba",
    explainManual: "Explicar valores ingresados",
    pastePlaceholder: "Pega líneas, ej. Hemoglobin: 11.4 g/dL (12.0 - 15.5)",
    insertSample: "Insertar texto de ejemplo",
    explainPasted: "Explicar texto pegado",
    pillar1Title: "Cálculo Determinista de Rangos",
    pillar1Desc:
      "Los avisos de alto, bajo y normal se calculan estrictamente en código con las cifras del laboratorio, nunca por IA.",
    pillar2Title: "Explicaciones Curadas y Seguras",
    pillar2Desc:
      "Las descripciones provienen de nuestra base estructurada, con un filtro que bloquea diagnósticos o recetas.",
    pillar3Title: "Efímero por Defecto",
    pillar3Desc:
      "Sin registro. Elimina tus datos con un clic cuando quieras o deja que caduquen automáticamente en 24 horas.",
    sampleReportBadge: "Informe de Muestra Interactivo",
    sessionReportBadge: "Tu Informe de Sesión",
    listen: "Escuchar",
    stopAudio: "Detener Audio",
    exportTxt: "Exportar .txt",
    printPdf: "Imprimir / PDF",
    analyzeAnother: "Analizar otro",
    overviewTitle: "Resumen en Lenguaje Claro",
    guardrailVerified: "Control automático de seguridad",
    safeTemplate: "Plantilla Segura Verificada",
    medicalDisclaimer:
      "Aviso Médico: Solo informativo; no constituye diagnóstico médico ni recomendación de tratamiento. Consulta siempre tus resultados con un profesional de la salud.",
    rangeCheckTitle: "Comprobación de Rangos",
    testsLabel: "pruebas",
    withinShort: "En rango",
    aboveShort: "Alto",
    belowShort: "Bajo",
    verifyShort: "Verificar",
    questionsTitle: "Preguntas Útiles para tu Visita Médica",
    copyQuestions: "Copiar preguntas",
    copied: "¡Copiado!",
    breakdownTitle: "Detalle por Prueba",
    filterAll: "Todas",
    filterOutside: "Fuera de rango",
    filterWithin: "En rango",
    filterVerify: "Por verificar",
    noTestsMatch: "Ninguna prueba coincide con este filtro.",
    flagWithin: "En rango",
    flagAbove: "Por encima",
    flagBelow: "Por debajo",
    flagUnknown: "Rango no listado",
    flagVerify: "Por verificar",
    labFlagLabel: "Marca del lab:",
    sourceLineLabel: "Línea extraída:",
    refLabel: "Ref:",
    notListed: "No indicado",
    lowerLabel: "Menor",
    bandLabel: "Rango del laboratorio",
    higherLabel: "Mayor",
    whatMeasures: "Qué mide esta prueba",
    whyOrdered: "Por qué se solicita:",
    clinicianReviewed: "Revisado por clínico",
    pendingReview: "Borrador educativo · Revisión clínica pendiente",
    noCuratedFallback:
      "Esta prueba se leyó de tu informe, pero aún no tiene descripción en nuestra biblioteca. Pregunta a tu médico cómo encaja en tu perfil.",
    compareTitleStart: "Compara dos informes",
    compareTitleAccent: "de distintas fechas.",
    compareSubtitle:
      "Sube o pega dos informes de diferentes fechas. LabLens empareja pruebas solo cuando coinciden nombre y unidad.",
    compareInputsTitle: "Entradas de los dos informes",
    trySampleCompare: "Probar Comparación",
    earlierLabelPlaceholder: "Fecha anterior (ej. Ene 2026)",
    recentLabelPlaceholder: "Fecha reciente (ej. Abr 2026)",
    uploadOptional: "Subir PDF / foto (opcional)",
    pasteEarlierPlaceholder: "O pega líneas del informe anterior...",
    pasteRecentPlaceholder: "O pega líneas del informe reciente...",
    compareBtn: "Comparar Informes",
    compareOverviewTitle: "Resumen de Comparación",
    matchedLabel: "coincidencias",
    compareAnother: "Comparar otros dos",
    skippedUnitMismatch: "Omitidas por unidades distintas:",
    compareDisclaimer:
      "Aviso Médico: Solo informativo; comenta estas tendencias con un profesional de la salud.",
    compareQuestionsTitle: "Preguntas sobre estas tendencias",
    translatingBanner: "Traduciendo resumen y explicaciones...",
    privacyTitle: "Arquitectura de Privacidad y Seguridad",
    privacySessionTitle: "Modo Solo Sesión",
    privacyAiTitle: "Manejo de IA y Extracción",
    privacyAnalyticsTitle: "Sin Analíticas de Terceros ni PII en Logs",
    privacyGuardrailTitle: "Controles Clínicos y Cumplimiento",
  },
  fr: {
    privateSession: "Session Privée",
    home: "Accueil",
    privacySafety: "Confidentialité & Sécurité",
    deleteMyData: "Supprimer mes données",
    deleting: "Suppression...",
    dataDeleted: "Données supprimées",
    singleReport: "Un Bilan",
    compareDates: "Comparer Deux Dates",
    heroPill: "Session temporaire · Suppression auto 24h · Zéro traceur",
    heroTitleStart: "Comprenez votre bilan,",
    heroTitleAccent: "calmement et clairement.",
    heroSubtitle:
      "Importez un PDF ou une photo, saisissez vos valeurs ou collez le texte. Chaque résultat est comparé par code à l'intervalle de référence.",
    tabUpload: "Importer PDF / Photo",
    tabManual: "Saisie Manuelle",
    tabPaste: "Coller le Texte",
    tryDemo: "Essayer la Démo",
    analyzingTitle: "Analyse attentive de votre bilan...",
    step1: "Extraction sécurisée des mesures",
    step2: "Comparaison par code avec les valeurs de référence",
    step3: "Génération du résumé clair et des questions pour votre médecin",
    dropTitle: "Déposez votre bilan ici, ou cliquez pour parcourir",
    dropSub: "PDF, PNG, JPG, WEBP jusqu'à 15 Mo · Chiffré et purgé après 24 heures",
    colTestName: "Nom du test",
    colResult: "Résultat",
    colUnit: "Unité",
    colRange: "Intervalle de référence",
    addRow: "Ajouter un autre test",
    explainManual: "Expliquer ces valeurs",
    pastePlaceholder: "Collez des lignes, ex. Hemoglobin: 11.4 g/dL (12.0 - 15.5)",
    insertSample: "Insérer un exemple",
    explainPasted: "Expliquer le texte collé",
    pillar1Title: "Vérification Déterministe",
    pillar1Desc:
      "Les statuts haut, bas et normal sont calculés par code à partir des chiffres du laboratoire, jamais devinés par l'IA.",
    pillar2Title: "Explications Encadrées",
    pillar2Desc:
      "Les définitions proviennent d'une base structurée, avec un filtre bloquant tout diagnostic ou prescription.",
    pillar3Title: "Éphémère par Défaut",
    pillar3Desc:
      "Sans compte. Supprimez vos données en un clic ou laissez-les expirer automatiquement après 24 heures.",
    sampleReportBadge: "Bilan Exemple Interactif",
    sessionReportBadge: "Votre Bilan de Session",
    listen: "Écouter",
    stopAudio: "Arrêter l'audio",
    exportTxt: "Exporter .txt",
    printPdf: "Imprimer / PDF",
    analyzeAnother: "Analyser un autre",
    overviewTitle: "Vue d'ensemble en langage clair",
    guardrailVerified: "Contrôle de sécurité automatisé",
    safeTemplate: "Modèle Sûr Vérifié",
    medicalDisclaimer:
      "Avertissement Médical : À titre informatif uniquement — ne constitue ni un diagnostic médical ni un avis thérapeutique. Discutez toujours de vos résultats avec un professionnel de santé.",
    rangeCheckTitle: "Contrôle des Intervalles",
    testsLabel: "tests",
    withinShort: "Dans la norme",
    aboveShort: "Au-dessus",
    belowShort: "En dessous",
    verifyShort: "À vérifier",
    questionsTitle: "Questions utiles pour votre médecin",
    copyQuestions: "Copier les questions",
    copied: "Copié !",
    breakdownTitle: "Détail par analyse",
    filterAll: "Tous",
    filterOutside: "Hors norme",
    filterWithin: "Dans la norme",
    filterVerify: "À vérifier",
    noTestsMatch: "Aucun test ne correspond à ce filtre.",
    flagWithin: "Dans la norme",
    flagAbove: "Au-dessus",
    flagBelow: "En dessous",
    flagUnknown: "Norme non indiquée",
    flagVerify: "À vérifier",
    labFlagLabel: "Marqueur labo :",
    sourceLineLabel: "Ligne extraite :",
    refLabel: "Réf :",
    notListed: "Non indiqué",
    lowerLabel: "Bas",
    bandLabel: "Zone de référence",
    higherLabel: "Élevé",
    whatMeasures: "Ce que cela mesure",
    whyOrdered: "Pourquoi prescrit :",
    clinicianReviewed: "Relu par un clinicien",
    pendingReview: "Brouillon éducatif · Relecture clinique en attente",
    noCuratedFallback:
      "Cette mesure a été extraite de votre bilan, mais sa description n'est pas encore dans notre bibliothèque.",
    compareTitleStart: "Comparez deux bilans",
    compareTitleAccent: "à des dates différentes.",
    compareSubtitle:
      "Importez ou collez deux bilans de dates différentes. La comparaison ne se fait que lorsque le nom et l'unité correspondent.",
    compareInputsTitle: "Bilans à comparer",
    trySampleCompare: "Essayer la comparaison",
    earlierLabelPlaceholder: "Date antérieure (ex. Janv 2026)",
    recentLabelPlaceholder: "Date récente (ex. Avr 2026)",
    uploadOptional: "Importer PDF / photo (optionnel)",
    pasteEarlierPlaceholder: "Ou collez l'ancien bilan...",
    pasteRecentPlaceholder: "Ou collez le bilan récent...",
    compareBtn: "Comparer les bilans",
    compareOverviewTitle: "Résumé comparatif",
    matchedLabel: "correspondances",
    compareAnother: "Comparer d'autres bilans",
    skippedUnitMismatch: "Ignorés pour unités différentes :",
    compareDisclaimer:
      "Avertissement Médical : À titre informatif uniquement — discutez de ces évolutions avec votre médecin.",
    compareQuestionsTitle: "Questions sur ces évolutions",
    translatingBanner: "Traduction du résumé et des explications...",
    privacyTitle: "Architecture Confidentialité & Sécurité",
    privacySessionTitle: "Mode Session Uniquement",
    privacyAiTitle: "Traitement IA & Extraction",
    privacyAnalyticsTitle: "Zéro Analytique & Aucune PII dans les Journaux",
    privacyGuardrailTitle: "Garde-fous Cliniques & Conformité",
  },
};

/**
 * Bilingual localization helper (English / Simplified Chinese) for the SC2 Co-op Overlay frontend.
 */

var gLanguage = 'en';

const OVERLAY_ZH_CN = {
  // Results & labels
  'Victory': '胜利',
  'Defeat': '失败',
  'Victory!': '胜利！',
  'Defeat!': '失败！',
  'kills': '击杀',
  'created': '生产',
  'lost': '损失',
  'Amon': '埃蒙',
  'NO DATA': '暂无数据',
  // Difficulties
  'Casual': '休闲',
  'Normal': '普通',
  'Hard': '困难',
  'Brutal': '残酷',
  'Weekly': '每周突变',
  'Custom': '自定义',
  // Commanders (18 Co-op Commanders)
  'Raynor': '雷诺',
  'Kerrigan': '凯瑞甘',
  'Artanis': '阿塔尼斯',
  'Swann': '斯旺',
  'Zagara': '扎加拉',
  'Vorazun': '沃拉尊',
  'Karax': '卡拉克斯',
  'Abathur': '阿巴瑟',
  'Alarak': '阿拉纳克',
  'Nova': '诺娃',
  'Stukov': '斯图科夫',
  'Fenix': '菲尼克斯',
  'Dehaka': '德哈卡',
  'Han & Horner': '霍纳与汉',
  'Tychus': '泰凯斯',
  'Zeratul': '泽拉图',
  'Stetmann': '斯台特曼',
  'Mengsk': '蒙斯克',
  // Maps (15 Co-op Missions)
  'Chain of Ascension': '升格之链',
  'Cradle of Death': '死亡摇篮',
  'Dead of Night': '亡者之夜',
  'Lock & Load': '天界封锁',
  'Malwarfare': '净网行动',
  'Miner Evacuation': '营救矿工',
  'Mist Opportunities': '迷雾机会',
  'Oblivion Express': '湮灭快车',
  'Part and Parcel': '聚铁成兵',
  'Rifts to Korhal': '克哈裂痕',
  'Scythe of Amon': '埃蒙之镰',
  'Temple of the Past': '往日神庙',
  'The Vermillion Problem': '熔火危机',
  'Void Launch': '虚空降临',
  'Void Thrashing': '虚空撕裂',
};

const CHART_TITLES = {
  en: {
    army: 'Army value',
    supply: 'Supply used',
    killed: 'Kill count',
    mining: 'Resource collection rate',
    minerals: 'Minerals',
    vespene: 'Vespene',
    resources: 'Resources',
  },
  zh_CN: {
    army: '部队价值',
    supply: '已用人口',
    killed: '击杀数量',
    mining: '资源采集速率',
    minerals: '晶体矿存量',
    vespene: '高能瓦斯存量',
    resources: '总资源存量',
  },
};

function setOverlayLanguage(lang) {
  gLanguage = lang === 'zh_CN' ? 'zh_CN' : 'en';
  const amonEl = document.getElementById('CMname3');
  if (amonEl) {
    amonEl.textContent = tOverlay('Amon');
  }
}

function tOverlay(text) {
  if (gLanguage !== 'zh_CN' || text == null) return text;
  const key = String(text);
  if (key in OVERLAY_ZH_CN) return OVERLAY_ZH_CN[key];
  if (key.startsWith('Brutal+')) return key.replace('Brutal+', '残酷+');
  return key;
}

function tChartTitle(type) {
  const table = CHART_TITLES[gLanguage] || CHART_TITLES.en;
  return table[type] || CHART_TITLES.en[type] || type;
}

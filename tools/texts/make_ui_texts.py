# SPDX-License-Identifier: GPL-3.0-only
# Writes the UI part of Content/Texts/{English,Russian,SimplifiedChinese}.xml; tags as Loc.Tag makes them.
import re, sys
from xml.sax.saxutils import escape
root = sys.argv[1]
def tag(en): return "subavionics.ui." + "".join(c.lower() for c in en if c.isascii() and c.isalnum())
ui = [  # English, Russian, Simplified Chinese
 ("PILOT REMOTE","ПУЛЬТ ПИЛОТА","驾驶遥控器"),
 ("TCAS UNIT","БЛОК TCAS","TCAS 单元"),
 ("ECAM SPEAKER","ДИНАМИК ECAM","ECAM 扬声器"),
 ("Power","Питание","电源"),
 ("Mode","Режим","模式"),
 ("HELM WIRE","ПРОВОД РУЛЯ","操舵线路"),
 ("SUPPLY","НАПРЯЖЕНИЕ","供电"),
 ("DISPLAY","ДИСПЛЕЙ","显示"),
 ("CONTACTS","КОНТАКТЫ","目标数"),
 ("NEAREST","БЛИЖАЙШИЙ","最近"),
 ("STATUS","СОСТОЯНИЕ","状态"),
 ("BATTERY","БАТАРЕЯ","电池"),
 ("SIGNAL","СИГНАЛ","信号"),
 ("DRAW","РАСХОД","耗电"),
 ("VOL","ГРОМК.","音量"),
 ("LIMIT","ПРЕДЕЛ","上限"),
 ("OFF","ВЫКЛ","关"),
 ("ON","ВКЛ","开"),
 ("NOT WIRED","НЕ ПОДКЛЮЧЁН","未接线"),
 ("NOT FIXED","НЕ ЗАКРЕПЛЁН","未固定"),
 ("NO POWER","НЕТ ПИТАНИЯ","无电力"),
 ("TEST","ТЕСТ","自检"),
 ("LOW POWER","МАЛО ПИТАНИЯ","电力不足"),
 ("AVAIL","ГОТОВ","可用"),
 ("OK","OK","正常"),
 ("CHECK","ПРОВЕРИТЬ","检查"),
 ("LOW","НИЗКОЕ","偏低"),
 ("NORMAL","НОРМА","正常"),
 ("LINKED","СВЯЗЬ ЕСТЬ","已连接"),
 ("LINK LOST","СВЯЗЬ ПОТЕРЯНА","连接中断"),
 ("NO BATT","НЕТ БАТАРЕИ","无电池"),
 ("NOT ALLOWED","НЕ РАЗРЕШЕНО","不允许"),
 ("NO MCDU","НЕТ MCDU","无 MCDU"),
 ("NONE","НЕТ","无"),
 ("APU FIRE","ПОЖАР ВСУ","APU 火警"),
 ("SHUT DOWN: FUEL","ОСТАНОВ: ТОПЛИВО","停机：燃料耗尽"),
 ("SHUT DOWN: NO AIR","ОСТАНОВ: НЕТ ВОЗДУХА","停机：缺氧"),
 ("SHUT DOWN: WATER","ОСТАНОВ: ВОДА","停机：进水"),
 ("SHUT DOWN: FIRE","ОСТАНОВ: ПОЖАР","停机：火灾"),
 ("SHUT DOWN: EGT","ОСТАНОВ: EGT","停机：排气温度过高"),
 ("SHUT DOWN: DAMAGE","ОСТАНОВ: ПОВРЕЖДЕНИЕ","停机：损坏"),
 ("FLAP OPENING","ЗАСЛОНКА ОТКРЫВАЕТСЯ","进气门开启中"),
 ("FLAP OPEN","ЗАСЛОНКА ОТКРЫТА","进气门已开启"),
 ("STARTING","ЗАПУСК","启动中"),
 ("AVAIL  GEN {0} %","ГОТОВ  ГЕН {0} %","可用  发电机 {0}%"),
 ("COOLING {0} S","ОХЛАЖДЕНИЕ {0} С","冷却中 {0} 秒"),
 ("SPOOL DOWN","ОСТАНОВКА ТУРБИНЫ","涡轮停转中"),
 ("Dashed path grey","Пунктирный маршрут серым","虚线航路显示为灰色"),
 ("APU sounds: no whine","Звуки ВСУ: без свиста","APU 声音：去除尖啸"),
 ("MCDU companion port","Порт компаньона MCDU","MCDU 伴侣程序端口"),
 ("Reconnect attempts","Попыток переподключения","重连次数"),
 ("Retry every (s)","Повтор каждые (с)","重试间隔（秒）"),
 ("Reconnect now","Переподключиться сейчас","立即重连"),
 ("Panels with companion","Панели при подключённом компаньоне","连接伴侣程序时仍显示面板"),
 ("Remote range (m)","Дальность пульта (м)","遥控器范围（米）"),
]
seen = {}
for e,_,_ in ui:
    t = tag(e)
    assert t not in seen, (e, seen.get(t))
    seen[t] = e
col = {"English":0, "Russian":1, "SimplifiedChinese":2}
for name, i in col.items():
    p = f"{root}/Content/Texts/{name}.xml"
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"\n  <!-- device windows and mod settings.*?<!-- end of device windows -->", "", s, flags=re.S)
    block = "\n  <!-- device windows and mod settings (src/Links/Loc.cs: the tag is the English, letters and digits only) -->\n"
    block += "".join(f"  <{tag(r[0])}>{escape(r[i])}</{tag(r[0])}>\n" for r in ui)
    block += "  <!-- end of device windows -->"
    s = s.replace("\n</infotexts>", block + "\n</infotexts>")
    open(p, "w", encoding="utf-8").write(s)
print(len(ui), "texts")

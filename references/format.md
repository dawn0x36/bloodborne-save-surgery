# 存档格式知识(已 21 重验证)

适用于 Bloodborne v1.09 明文解密存档(shadPS4 及衍生移植层,格式一致)。

## 目录结构

```
<数据根>\user\savedata\1\<地区ID,如 CUSA01363>\SPRJ0005\
├── userdata0000..0010   每个角色槽一个文件(约 1.25MB,新档更小)
├── backup000N           对应槽的滚动备份(=上一存档点,内容通常不同)
└── userdata0010         系统槽(约 256KB)
```

- 明文未加密,无校验和——位编辑不会"格式损坏",风险只在语义层
- 存档时游戏先写 backup 再写 userdata
- 角色名:username 偏移附近,UTF-16LE 且存储有一个字节错位(读时偏 1 字节)

## 分区定位(经典公式;新档可靠,老档漂移)

```
搜 0xF000 后第一个 "FACE"(0x46 41 43 45)
→ appearance = FACE + 4
→ inventory  = appearance - 4 - 34028
→ username   = inventory - 469
→ 旗标区基址 = username + 68545
位置:loaded_map = 文件头 bytes[4..8](u32 LE,如 0x20000000 = m32)
坐标:搜 "LCED"(4C 43 45 44)后找 FF FF FF FF 00×8 模式,其后 3 个 float32(x,y,z)
```

**漂移警告**:角色道具/装备增长会推移所有分区。老档必须重新锚定(见
SKILL.md 锚定一节),且错位基址(±200 内)读数"看起来也合理"——务必用
状态确定的旗标验证(打过的 BOSS 应 SET,没打的应 clear)。

## 事件旗标区(核心)

```
旗标 ID(十进制,如 13201800 = 罗姆)
  组 group = ID ÷ 1000
  后缀 suffix = ID mod 1000
  → 银行内字节 = suffix ÷ 8        (0..124)
  → 位 mask = 1 << (7 - suffix mod 8)   MSB 优先!

存档旗标区 = 每组一个 125 字节"银行",按组号升序拼接。
```

### 地图组银行偏移表(相对旗标区基址)

```
12101@21002  12111@21127  12201@21252  12301@21377  12401@21502
12411@21627  12421@21752  12501@21877  12601@22002  12701@22127
12801@22252  12901@22377  13201@22502  13301@22627  13401@22752
13501@22877  13601@23002
```

组号规律:`12x0y` = 地图 `mXY` 的子图组(例:12401/12411/12421 = m24_00/01/02,
即雅南+教会区三子图;13201 = 拜尔沃斯/月畔湖;12601 = 曼西斯)。
未列出的组号(如 12901/13001/13101)位于表中间的空档,银行占位存在。

### BOSS 旗标 ID(后缀 800 = 击杀主位,850 = 二号位,700 = 相位位)

```
gehrman 12101800        moon_presence 12101850   witch_of_hemwick 12201800
blood_starved_beast 12301800   vicar_amelia 12401800
cleric_beast 12411700   father_gascoigne 12411800
celestial_emissary 12421700   ebrietas 12421800
martyr_logarius 12501800      mergos_wet_nurse 12601800
micolash 12601850       shadows_of_yharnam 12701800
one_reborn 12801800     rom 13201800
amygdala 13301800       ludwig 13401800   laurence 13401850
lady_maria 13501800     living_failures 13501850   orphan_of_kos 13601800
```

注意:同一 BOSS 常有多个相关位(700/800/850 等),"mp"区(旗标区前段
约 rel 1650-2400)还有地图点状态位——只动你确定语义的位。

### 全局组(已知局限,未测绘)

NPC 任务线/徽章旗标在全局组(如 Eileen 50001900 → 组 50001),其银行位于
旗标区前段(约 0..21000),**位置尚未测绘**。想做 NPC 任务手术需先做差分
测绘(见 playbooks.md 的失败案例与测绘思路)。

## 旗标 ID 从哪查

- 事件脚本引用表:Peliarch 的 bb-archipelago-public 仓库(git.peliarch.ca)
  `research/joined/event_flag_references.tsv` —— 游戏全部 SetEventFlag 字面量
- BOSS→ID:上表或 tools/bb-flagtool.py 内置
- 追踪器逻辑(含任务线检查点):同仓库 tests/fixtures/tracker-logic-cases.json

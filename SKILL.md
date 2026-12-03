---
name: bloodborne-save-surgery
description: Use when 用户要修改/抢救/手术 Bloodborne(血源诅咒)PC 移植版(bbport/shadPS4 系)的存档:BOSS 复活或标死、事件旗标读写、血月/任务线状态、角色位置传送、坏档回滚(backup000N 机制)、位置移植、"读档卡死"诊断,或提到 bb-flagtool / save-tools / 事件旗标 / userdata000N / SPRJ0005 / CUSA01363 存档。包含完整已验证的存档旗标格式知识与自带工具链,适用于任何 1.09 明文存档(shadPS4 / bbport 移植层)。
---

# Bloodborne 存档外科手术(通用版)

适用:Bloodborne v1.09 的**明文解密存档**(shadPS4 及其衍生移植层生成的存档,
格式相同:每角色槽一个 `userdata000N` 文件,同目录 `backup000N` 为滚动备份)。

## 环境定位(任何机器上先做这三步)

1. 找存档目录: `<游戏/模拟器数据根>\user\savedata\1\CUSA01363\SPRJ0005\`
   (bbport 系移植层的数据根=游戏目录本身;shadPS4=其用户目录)
2. 找一个 Python 3(任意版本;bbport 懒人包自带 `python\python.exe`)
3. 把本 skill 的 `tools\` 目录里的工具复制到顺手的位置(或原地运行)

## 铁律

1. **游戏完全退出后再动存档**——运行中修改会被退出时的内存状态覆盖
2. **先快照**(整目录拷贝,带日期命名)
3. 一次只改一个位,读档验证
4. 尊重用户进度:只动"手术目标",不做全盘回滚(除非用户明确要求)

## 核心格式(21 个 BOSS 旗标交叉验证,详见 references/format.md)

```
旗标 ID(十进制) → 组=ID÷1000,后缀=ID mod 1000
→ 银行内字节=后缀÷8,位=1<<(7-后缀 mod 8)   [MSB 优先]
存档旗标区 = 每组一个 125 字节银行,按组号升序拼接
地图组银行偏移表(相对旗标区基址)+ 21 个 BOSS 旗标 ID 表:见 references/format.md
```

## 基址锚定(最大坑)

- **新档**:工具自动锚定(FACE 链公式)即可
- **老档**(道具多、进度深):布局漂移,公式失效 → 用 `tools\anchor-scan.py`
  富指纹扫描(按该角色实际 BOSS 进度改期望表),或 `--base` 手动
- 验证锚定:读几个状态确定的 BOSS(打过的应 SET、没打的应 clear)
- 示例(某实际存档,仅演示格式):`userdata0002 → --base 0x3B224`

## 工具(自带,见 tools\ 与 references/tools.md)

- `bb-flagtool.py` — 旗标读写器(BOSS 名/数字 ID,--set/--clear/--info/all)
- `anchor-scan.py` — 老档基址富指纹定位
- `bb-flags.js` / `bb-pos.py` 等 Node/Python 辅助读取器

## 手术流程库(实战验证,详见 references/playbooks.md)

坏档回滚、位置移植、参照存档差分(状态继承)、二分定位、缺资源诱饵、
组合战例(血月激活全程)与失败教训(NPC 任务线=全局组未测绘)。

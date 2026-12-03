# 工具链(全部内置在本 skill 的 tools\ 目录,复制走即可用)

运行 .py 工具:任意 Python 3;运行 .js 工具:Node.js。

## bb-flagtool.py(主力:旗标读写器)

```bash
# 全部 BOSS 状态(老档加 --base,基址由 anchor-scan.py 求得)
python bb-flagtool.py <存档文件> all [--base 0x??????]

# 查单个旗标(BOSS 名或数字 ID)
python bb-flagtool.py userdata0002 rom --base 0x3B224
python bb-flagtool.py userdata0002 13201800 --info

# 置位 / 清位(直接写盘,改前务必快照)
python bb-flagtool.py <存档> 13201800 --set
python bb-flagtool.py <存档> lady_maria --clear
```

内置 21 个 BOSS 名→旗标 ID 映射;任意地图事件旗标直接传数字 ID。
自动锚定用 FACE 链公式(新档可靠);老档漂移时用 --base 手动指定。

## anchor-scan.py(老档基址富指纹扫描)

**用前必须把脚本顶部的 pos_expect / neg_expect 改成该角色实际进度**:
- pos_expect:已击杀 BOSS 的 (rel, mask) 对(参照 BOSS 旗标 ID 表换算)
- neg_expect:未击杀 BOSS 的 (rel, mask) 对(负锚点防误锚)

运行后输出 `best flags base`,即旗标区基址,传给 bb-flagtool.py 的 --base。
存档每次变动后基址可能漂移,需重扫。

## bb-flags.js(BOSS 状态速查,Node)

```bash
node bb-flags.js <存档文件>    # 打印全部 BOSS DEAD/alive(FACE 链公式)
```

## bb-pos.js(角色位置读取,Node)

```bash
node bb-pos.js <存档文件>      # 打印 loaded_map(如 0x20000000=m32)+ x/y/z 坐标
```

## 位置移植(Node 片段,详见 playbooks.md 案例 2)

把"安全落点"的 map+坐标写进坏档:map=bytes[4..8](u32 LE);
坐标=LCED 后 FF×4+00×8 模式处的 3 个 float32。

## check-dump.ps1(游戏本体 dump 验收,PowerShell)

拖拽式:验证一份 Bloodborne 1.09 dump 的地区 ID、版本、关键文件完整性、
双参照哈希(param 档案)、音效库规模。鉴别"被裁剪的二手 dump"。

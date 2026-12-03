# Bloodborne Save Surgery

Agent skill + standalone toolchain for surgical editing of **Bloodborne v1.09 plaintext saves** (shadPS4 and its PC-port derivatives — the format is identical). Resurrect bosses, fix "save loads forever" softlocks, transplant character positions, and inherit game states such as the Paleblood Moon. The flag-format knowledge has been cross-verified against real saves with all 21 boss flags.

**[中文说明见下方](#中文说明)**

## What's inside

| Path | Contents |
|---|---|
| `SKILL.md` | Agent skill entry: environment setup, safety rules, core format, anchor strategy |
| `references/format.md` | Verified save format: layout, flag banks, map-group offset table, 21 boss flag IDs |
| `references/tools.md` | Tool usage documentation |
| `references/playbooks.md` | 6 battle-tested playbooks (rollback, position transplant, state inheritance, flag bisecting, decoy files) plus documented failure cases |
| `tools/bb-flagtool.py` | Main flag reader/writer (boss names or numeric IDs; `--set` / `--clear` / `--info` / `all`) |
| `tools/anchor-scan.py` | Rich-fingerprint scanner to relocate the flag-region base on deep saves |
| `tools/bb-flags.js` | Quick boss status dump (Node) |
| `tools/bb-pos.js` | Character position reader (Node) |
| `tools/check-dump.ps1` | Verify a Bloodborne 1.09 dump (region, version, file integrity) |

## Requirements

- Python 3 (for `.py` tools) and/or Node.js (for `.js` tools). Zero third-party dependencies.
- A Bloodborne v1.09 **decrypted plaintext save**: `userdata000N` under
  `<data-root>\user\savedata\1\CUSA01363\SPRJ0005\`.
  shadPS4 and bbport-style PC ports produce these directly.

## Install as an agent skill

```bash
git clone https://github.com/dawn0x36/bloodborne-save-surgery ~/.agents/skills/bloodborne-save-surgery
```

OpenCode scans `~/.agents/skills/`; Claude-style agents also accept `~/.claude/skills/bloodborne-save-surgery`. The agent then auto-triggers this skill whenever you ask about Bloodborne saves, event flags, boss revival, or softlock rescue.

All tools also work completely standalone — no agent required.

## Quick start

```bash
# All boss status (fresh saves anchor automatically via the FACE chain)
python tools/bb-flagtool.py path/to/userdata0002 all

# Deep saves drift: relocate the flag base first...
#   ...edit the pos_expect/neg_expect tables at the top of the script
#   to match that character's actual boss progress, then:
python tools/anchor-scan.py path/to/userdata0002

# ...then pass the base explicitly
python tools/bb-flagtool.py userdata0002 rom --base 0x3B224

# Resurrect a boss / mark a boss dead
python tools/bb-flagtool.py userdata0002 rom --clear
python tools/bb-flagtool.py userdata0002 lady_maria --set
```

## Golden rules (read before editing)

1. **Exit the game completely** before touching saves — a running game rewrites them from memory on exit.
2. **Snapshot first**: copy the whole save directory, date-named.
3. Flip **one bit at a time**, then load and verify.
4. Old saves drift, and a base that is ±200 bytes off still produces readings that "look plausible" — always validate the anchor: defeated bosses must read SET, unkilled ones clear.

## Known limitations

- NPC quest-line and badge flags live in *global banks* whose positions are not yet mapped — quest-line surgery is not currently possible (see `references/playbooks.md` for the mapping approach).
- The rolling `backup000N` only rolls back a single save point; event flags are often written within two.
- Format knowledge verified on v1.09 saves only; other game versions are untested.

## Credits

- Event flag ID reference: Peliarch's bb-archipelago (`research/joined/event_flag_references.tsv` — every `SetEventFlag` literal in the game).
- Community pre-boss save packs (Nexus "All Boss Save Files") make excellent diff references for state inheritance.

## License

[MIT](LICENSE)

---

# 中文说明

**Bloodborne 存档外科手术** —— 针对 Bloodborne v1.09 **明文解密存档**（shadPS4 及其衍生 PC 移植层，格式完全一致）的 agent skill + 独立工具链。可用于：BOSS 复活/标死、事件旗标读写、"读档卡死"抢救、角色位置移植、血月等游戏状态继承。核心旗标格式知识已在真实存档上经 21 个 BOSS 旗标交叉验证。

## 内容

| 路径 | 内容 |
|---|---|
| `SKILL.md` | Agent skill 入口：环境定位、铁律、核心格式、锚定策略 |
| `references/format.md` | 已验证的存档格式：分区定位、旗标银行、地图组偏移表、21 个 BOSS 旗标 ID |
| `references/tools.md` | 工具使用文档 |
| `references/playbooks.md` | 6 个实战验证的手术流程（坏档回滚、位置移植、状态继承、二分定位、诱饵文件、组合战例）+ 失败教训 |
| `tools/bb-flagtool.py` | 主力旗标读写器（BOSS 名或数字 ID；`--set` / `--clear` / `--info` / `all`） |
| `tools/anchor-scan.py` | 老档基址富指纹扫描 |
| `tools/bb-flags.js` | BOSS 状态速查（Node） |
| `tools/bb-pos.js` | 角色位置读取（Node） |
| `tools/check-dump.ps1` | Bloodborne 1.09 dump 验收（地区/版本/文件完整性） |

## 环境要求

- Python 3（`.py` 工具）和/或 Node.js（`.js` 工具），零第三方依赖
- Bloodborne v1.09 明文存档：`<数据根>\user\savedata\1\CUSA01363\SPRJ0005\userdata000N`
  （shadPS4 / bbport 系移植层直接产出此格式）

## 安装为 agent skill

```bash
git clone https://github.com/dawn0x36/bloodborne-save-surgery ~/.agents/skills/bloodborne-save-surgery
```

OpenCode 扫描 `~/.agents/skills/`；Claude 系 agent 也接受 `~/.claude/skills/bloodborne-save-surgery`。装好后，当你提到 Bloodborne 存档、事件旗标、BOSS 复活、读档卡死时，agent 会自动触发本 skill。

全部工具也可完全独立使用，不需要任何 agent。

## 快速上手

```bash
# 全部 BOSS 状态（新档经 FACE 链公式自动锚定）
python tools/bb-flagtool.py 存档路径/userdata0002 all

# 老档漂移：先重扫基址——把脚本顶部的 pos_expect / neg_expect
# 期望表改成该角色实际的 BOSS 进度，再运行：
python tools/anchor-scan.py 存档路径/userdata0002

# 然后显式传 --base
python tools/bb-flagtool.py userdata0002 rom --base 0x3B224

# 复活 BOSS / 标死 BOSS
python tools/bb-flagtool.py userdata0002 rom --clear
python tools/bb-flagtool.py userdata0002 lady_maria --set
```

## 铁律（改档前必读）

1. **游戏完全退出后再动存档**——运行中的游戏会在退出时用内存状态覆盖存档
2. **先快照**：整目录拷贝，带日期命名
3. 一次只改一个位，读档验证
4. 老档布局会漂移，且 ±200 字节的错位基址读出来的数"看起来也合理"——务必用状态确定的 BOSS 验证锚定：打过的必须 SET，没打的必须 clear

## 已知局限

- NPC 任务线 / 徽章旗标位于**未测绘的全局组**，任务线手术暂不可行（测绘思路见 `references/playbooks.md`）
- 滚动 `backup000N` 只能回退一个存档点，事件旗标常在两步内都已写入
- 格式知识仅验证于 v1.09 存档，其他版本未测

## 致谢

- 事件旗标 ID 参考表：Peliarch 的 bb-archipelago（`research/joined/event_flag_references.tsv`，游戏全部 `SetEventFlag` 字面量）
- 社区 BOSS 战前存档包（Nexus「All Boss Save Files」）是状态继承差分的绝佳参照

## 许可证

[MIT](LICENSE)

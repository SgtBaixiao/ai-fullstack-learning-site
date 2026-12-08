# 从运行参数与日志查本机启动失败

2026 年 12 月 8 日 · 起点诊断：全栈工程 · 核心 60 分钟，可选 60 分钟。

## 先跑三个命令，确认程序走到了哪一步

同一个读取目录的程序，有时在参数阶段就退出，有时走到读文件才退出。今天用一份离线样例找出证据，再修复一条误导日志：明明读到了文件，输出却说找不到。会在终端运行 Python 并能看懂异常处理即可开始。

前一课用运行标识和事件区分工具动作与任务终态；这次把相同的证据习惯用到本地进程，按阶段缩小排查范围。下一次综合复习计划用一份自造输入复查修改，今天留下一条可重跑的反例就可以衔接。

学完后，你要能用复现命令、退出码和阶段日志区分参数问题、文件读取问题和 JSON 格式问题，并用成功路径证明修复没有挡住正常启动。

## 两个输出通道，三道检查

```text
参数解析 → 读本机文件、解码与解析 JSON → 检查 titles 字段 → 输出篇数
```

参数解析决定是不是给了 `--data`。它通过之后，`stage=args status=ok` 只说明拿到了路径参数，不能证明文件存在。读文件随后可能遇到路径不存在、路径其实是目录，或文件字节无法用 UTF-8 解码。成功读取并解码之后，才轮到 JSON 语法和目录字段约定。`{"titles":[42]}` 是合法 JSON，但示例只接受字符串标题，所以它仍应被拒绝。

业务结果通过标准输出 `stdout` 返回；日志和参数报错写进标准错误 `stderr`。Shell 用退出码表示进程是否成功。这里正常是 0，缺参数由 `argparse` 返回 2，样例自己处理的载入失败返回 1。退出码 1 只能让调用方知道启动失败，具体原因要看日志。

## 复现三类错误和一个成功结果

下载练习包并解压。在 `starter` 目录运行 Python 3.9 或更新版本。在 bash 或 zsh 中可用 `$?` 读取上一条命令的退出码，请紧接着查看。示例用相对路径，它从终端当前所在目录查找文件。

```bash
python3 -B inspect_catalog.py
printf 'exit=%s\n' "$?"
python3 -B inspect_catalog.py --data absent.json
printf 'exit=%s\n' "$?"
python3 -B inspect_catalog.py --data broken.json
printf 'exit=%s\n' "$?"
python3 -B inspect_catalog.py --data catalog.json
printf 'exit=%s\n' "$?"
```

| 输入 | 退出码 | 起始版怎么说 |
| --- | --- | --- |
| 不传参数 | 2 | `argparse` 提示缺 `--data`；未进入载入阶段 |
| 不存在的文件 | 1 | 参数通过，然后是 `code=not_found` |
| 有尾随逗号的 `broken.json` | 1 | 参数通过，也报 `code=not_found`；这里报错归错了类 |
| 正常的 `catalog.json` | 0 | 载入通过，标准输出为 `titles=2` |

要单独看失败的业务输出与日志，可用 `python3 -B inspect_catalog.py --data broken.json >result.txt 2>startup.log`，紧接着看退出码，再读两个文件。成功命令从别的目录启动时如果报找不到，先检查 `pwd`，再改成从该目录可访问的文件路径。不要用改工作目录来解释 JSON 样本里确实存在的语法错误。

## 独立增加分阶段的原因码

先在 IDE 找共同的异常分支。让 `FileNotFoundError` 保留 `not_found`，`json.JSONDecodeError` 返回 `invalid_json`，文本解码失败返回 `invalid_encoding`，其余 `OSError` 返回 `read_error`。匹配异常时先处理具体类型，因为 `FileNotFoundError` 属于 `OSError`。保留字段形状失败的 `invalid_catalog`。失败都不应在标准输出冒出篇数，成功仍返回 `titles=2`。

```bash
python3 -B check_exercise.py -v
```

原有检查在子进程里覆盖缺参数、缺文件、目录当文件、无效 UTF-8、无效 JSON、合法 JSON 但字段不符，以及正常载入。加一份你自造的有效空目录 `{"titles":[]}` 或其它结构反例，先预测阶段、退出码和标准输出，再实际验证。

| 用时 | 动作 | 留下的材料 |
| --- | --- | --- |
| 10 分钟 | 预测四条命令最后能走到哪里。 | 一张预期表 |
| 15 分钟 | 重现坏文件，找出日志为什么误报不存在。 | 命令、日志、退出码和定位行 |
| 25 分钟 | 改异常分支、跑七项检查，再跑一个新输入。 | 最小差异、检查输出和新样本 |
| 10 分钟 | 把修复前后的原因码对照起来并答题。 | 一段可重现的说明 |

达到标准时，七项检查通过，坏 JSON 与缺文件可从日志区分，正常目录仍成功。新输入至少要验证一次原案例还没有证明的行为。

## 用三个问题检查理解

1. 为什么有 `stage=args status=ok`，还可能因为路径不存在而失败？下一步会看什么？
2. 合法但列表为空的目录与标题字段缺失的 JSON，预期退出码和业务输出各是什么？
3. 如果把 `OSError` 的捕获放在 `FileNotFoundError` 前面，缺文件会走到哪条日志？怎么用已有检查证明？

## 有第二小时再做

- 25 分钟：分别从 `starter` 和父目录启动。记录 `pwd`、同一相对参数的结果和修正命令，说明相对路径究竟相对于什么。
- 35 分钟：设计一份适合这个 CLI 的日志表，写清事件阶段、稳定原因码和调用方可做的下一步。增加一个新断言，验证失败时标准输出始终为空，以便后续脚本安全解析成功结果。

## 参考资料

- [Python 3.9：argparse](https://docs.python.org/3.9/library/argparse.html#argparse.ArgumentParser.error)。看 `error()` 的默认退出行为，对照缺参数时的标准错误和退出码。
- [Python 3.9：pathlib](https://docs.python.org/3.9/library/pathlib.html#pathlib.Path.read_text)。找 `read_text()` 的编码参数，再对照示例怎样把路径交给本机文件系统。
- [Python 3.9：json](https://docs.python.org/3.9/library/json.html#json.loads)。读返回值和 `JSONDecodeError`，分清语法通过和数据契约通过。

## 示例验证

用 Python 3.9.6 启动子进程检查：起始版七项中四项通过，另外三项暴露错误码归类问题。临时参考改动七项通过，额外的空目录输入返回 `titles=0` 和退出码 0。起始文件保留原样。

## 交回哪些证据

提交复现命令、修复前后的日志和退出码、最小代码差异及一组自造输入。说明重跑成功路径时，你查了哪个输出才能确认正常启动。

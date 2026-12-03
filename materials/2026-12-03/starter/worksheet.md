# JSON 响应练习单

先预测，再启动页面和检查。每份样本记下 `matchCount`、`items.length` 和页面文本。

| 样本 | 预期 | 修改前 | 修改后 |
| --- | --- | --- | --- |
| `catalog.json` |  |  |  |
| `empty.json` |  |  |  |
| `missing.json` |  |  |  |

记录缺字段样本的 HTTP 状态、响应正文、默认值所在行。解释为何 `items.length` 不能代替总数。写一个新的输入和断言，再用 `node --test check_exercise.mjs` 核对。

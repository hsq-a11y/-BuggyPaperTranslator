# BuggyPaperTranslator

一个批量翻译英文论文标题和摘要到中文的脚本，数据源为 `iccv2025.csv`，输出参考 `example_result.csv`，支持断点续传、重试与进度条。

## 环境配置

1) 安装 Python 3.9+。  
2) 安装依赖：
```bash
pip install -r requirements.txt
```
1) 配置 Hugging Face Token（Windows PowerShell 示例）：
```powershell
setx HF_TOKEN "你的真实 HuggingFace token"
```
重新打开终端以生效。

## 运行方式

```bash
python translator_legacy.py
```

## 行为说明：
- 读取 `iccv2025.csv`，逐行翻译标题与摘要，写入 `result.csv`。
- 如 `result.csv` 已存在，会从未完成的行继续翻译（断点续传）。
- 自动重试常见的网络/限流错误，并显示 tqdm 进度条。

## 文件说明
- `translator_legacy.py`：主脚本，包含翻译、重试、断点续传与进度显示。
- `iccv2025.csv`：输入数据。
- `example_result.csv`：输出格式示例。
- `result.csv`：运行后生成的翻译结果。
- `FIX_LOG.md`：修复记录。

## 提示
- 确保 `HF_TOKEN` 有可用额度；若遇到 402/429，可稍后重试或更换有配额的 Token。***
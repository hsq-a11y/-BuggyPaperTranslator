## FIX_LOG

#### translator_legacy.py

import request删除, 未使用

添加import csv, 用于csv.writer写出结果

import qtmd -> from tqdm import tqdm, 拼写错误

硬编码  -> 从environment中读取token : HF_TOKEN = os.getenv("HF_TOKEN")

模型名称closeai/chatgpt-6  -> openai/gpt-oss-120b:fastest

temperature过高调至0.2

max_tokens过低调至1024

df = pd.read_csv("papers.csv") -> df = pd.read_csv("iccv2025.csv")

time.sleep(1000) -> time.sleep(1.5)


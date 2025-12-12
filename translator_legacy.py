import os
import time
import csv
import pandas as pd
from openai import OpenAI
from openai import RateLimitError, APIError, APIConnectionError
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type
)
import logging
from tqdm import tqdm

# 这是一个假的 token，请替换成你自己的正确token，并从environment中读取，而非硬编码(已改)
HF_TOKEN = os.getenv("HF_TOKEN")
if HF_TOKEN is None:
    raise ValueError("Environment variable HF_TOKEN is not set.")

client = OpenAI(
    api_key=HF_TOKEN,
    # 这里的 base_url 已经过时，请查阅文档改为正确的base_url(已改)
    base_url="https://router.huggingface.co/v1",
)

# 配置日志（只输出 ERROR 级别，减少与进度条的干扰）
logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger(__name__)


@retry(
    retry=retry_if_exception_type((RateLimitError, APIConnectionError, APIError)),
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=1, min=4, max=64),
    reraise=True
)

def translate_text(text):  # 用来调用API翻译传入的文本
    model_name = "openai/gpt-oss-120b:fastest"

    system_prompt = (
        "请你作为一位本文研究领域的专家，翻译内容为中文，输入文本是论文标题或摘要，不要提示用户补充内容。保证翻译结果准确且符合学术表达习惯，内容连贯，不含多余的空格和换行符。"
    )

    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text}
            ],
            temperature=0.2,
            max_tokens=1024,
        )
        msg = response.choices[0].message
        content = getattr(msg, "content", None)

        if content is None:
            return None

        return content.strip()

    except (RateLimitError, APIConnectionError, APIError):
        raise

    except Exception as e:
        logger.error(f"Unexpected error during translation: {e}")
        return None


def main():
    df = pd.read_csv("iccv2025.csv")
    output_file = "result.csv"
    if len(df) == 0:
        print("No data to process")
        return

    # 断点续传
    processed_rows = 0
    if os.path.exists(output_file):
        try:
            with open(output_file, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                rows = list(reader)
                if rows:
                    processed_rows = max(0, len(rows) - 1)
        except Exception as e:
            processed_rows = 0

    write_mode = "a" if processed_rows > 0 else "w"

    with open(output_file, write_mode, encoding="utf-8", newline='') as f:
        writer = csv.writer(f)

        if write_mode == "w":
            writer.writerow(["title", "authors", "abstract", "date", "paper_url", "score", "title_cn", "abstract_cn"])
        
        total_rows = len(df)
        start_idx = processed_rows
        if start_idx >= total_rows:
            print("All rows already processed. Nothing to do.")
            return

        # 从断点继续显示进度条
        remaining = df.iloc[start_idx:]
        pbar = tqdm(
            remaining.iterrows(),
            total=len(remaining),
            desc="Translating",
            unit="paper",
            ncols=100,
            bar_format="{l_bar}{bar:40}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}]"
        )

        for index, row in pbar:
            title = row['title']
            abstract = row['abstract']
            authors = row['authors']
            date = row['date']
            paper_url = row['paper_url']
            score = row['score']
            
            # 更新进度条描述（固定长度，避免过长）
            pbar.set_description(f"Translating: {title[:36]}...")
            
            # 翻译标题
            try:
                cn_title = translate_text(title)
                if cn_title is None:
                    cn_title = ""
            except Exception as e:
                cn_title = ""
                pbar.write(f"[ERROR] Title failed at paper {index + 1}: {e}")

            time.sleep(1)
            
            # 翻译摘要
            try:
                cn_abstract = translate_text(abstract)
                if cn_abstract is None:
                    cn_abstract = ""
            except Exception as e:
                cn_abstract = ""
                pbar.write(f"[ERROR] Abstract failed at paper {index + 1}: {e}")
            
            writer.writerow([
                title,
                authors,
                abstract,
                date,
                paper_url,
                score,
                cn_title,
                cn_abstract
            ])
            
            if index < total_rows - 1:
                time.sleep(1.5)
        
        pbar.close()
        print(f"\nTranslation completed. Results saved to {output_file}")

if __name__ == "__main__":
    main()

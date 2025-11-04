import time
import httpx
from crack import Crack


# -*- encoding: utf-8 -*-
import ast
import yaml
from openai import OpenAI
from typing import List, Optional, Tuple, Any

# 加载配置文件
with open('config.yml', 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)

# 从配置中提取变量
MODELSCOPE_API_KEY = config['modelscope']['api_key']
MODELSCOPE_BASE_URL = config['modelscope']['base_url']
MODELSCOPE_MODEL_NAME = config['modelscope']['model_name']
COOKIE = config['cookie']
GEETEST_API_URL = config['api_urls']['geetest']
SIGN_API_URL = config['api_urls']['sign']
MAX_RETRIES = config['retry']['max_retries']
RETRY_DELAY = config['retry']['retry_delay']
MIN_WAIT_TIME = config['retry']['min_wait_time']

# 请求头配置（不从配置文件读取）
HEADERS = {
    "accept": "application/json, text/plain, */*",
    "accept-language": "zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6,zh-TW;q=0.5",
    "cache-control": "no-cache",
    "cookie": COOKIE,
    "pragma": "no-cache",
    "priority": "u=1, i",
    "referer": "https://www.natfrp.com/user/",
    "sec-ch-ua": '"Microsoft Edge";v="141", "Not?A_Brand";v="8", "Chromium";v="141"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-origin",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36 Edg/141.0.0.0"
}


def recognize_grid_captcha_with_qwen(
    image_url: str
) -> Optional[List[Tuple[int, int]]]:
    """
    使用 ModelScope (Qwen-VL) 并根据您提供的特定 3x3 网格提示词来识别图片。

    该函数会：
    1. 向模型发送图片 URL 和您指定的网格分析提示词。
    2. 期望模型返回一个字符串格式的 Python 列表，例如 "[(1, 1), (3, 2)]"。
    3. 尝试将此字符串解析为真实的 Python 列表并返回。

    :param image_url: 要识别的验证码图片的公开 URL。
    :return: 包含 (row, col) 坐标元组的列表。
             如果 API 失败返回 None。
             如果模型返回无法解析的文本，将打印警告并返回该原始文本。
    """
    
    if not MODELSCOPE_API_KEY:
        print("⚠️ 未提供 ModelScope API Key，无法进行识别。")
        return None

    # 1. 初始化 ModelScope 客户端
    try:
        client = OpenAI(
            api_key=MODELSCOPE_API_KEY,
            base_url=MODELSCOPE_BASE_URL
        )
    except Exception as e:
        print(f"❌ 初始化 OpenAI 客户端失败 (指向 ModelScope): {e}")
        return None

    # 2. 载入您提供的特定提示词
    prompt_text = """Your task is to analyze the provided image, which contains a 3x3 grid and a single "target" icon in the bottom-left corner.

                    Follow these steps:
                    1.  **Identify Target:** First, identify the object type of the single icon located in the bottom-left corner, outside the main grid.
                    2.  **Analyze Grid:** Scan the 3x3 grid of images.
                    3.  **Find Matches:** Locate all cells within the 3x3 grid that contain one or more objects of the same type as the target object (a comb). The match can be of any style, material, or color.
                    4.  **Format Output:** Report the locations of all matching cells as a single Python list of (row, column) tuples.

                    **Coordinate System:**
                    * Use a one-indexed (row, column) system (starting from 1).
                    * The top-left cell is (1, 1).
                    * The top-right cell is (3, 1).
                    * The bottom-left cell is (1, 3).
                    * The bottom-right cell is (3, 3).

                    Provide only the final list as your output.
                    Do not include any other text or comments."""

    print(f"🧠 正在调用 ModelScope (模型: {MODELSCOPE_MODEL_NAME}) 进行网格分析...")
    print(f"🖼️ 图片 URL: {image_url}")

    # 3. 构建 API 请求的消息体
    messages = [
        {
            "role": "system",
            "content": [{"type": "text", "text": "You are an AI assistant that analyzes images and follows instructions exactly. Your output must be only the requested format."}]
        },
        {
            "role": "user",
            "content": [
                {"type": "image_url", "image_url": {"url": image_url}},
                {"type": "text", "text": prompt_text},
            ]
        },
    ]

    # 4. 调用 API 并获取响应
    # try:
    if True:
        response = client.chat.completions.create(
            model=MODELSCOPE_MODEL_NAME,
            messages=messages,
        )
        # print(messages)
        # print(response)
        
        # 提取模型返回的文本内容
        model_response_text = response.choices[0].message.content.strip()
        print(f"🎯 ModelScope 原始回答: {model_response_text}")

        # 5. 尝试将模型的字符串响应解析为 Python 列表
        try:
            # 使用 ast.literal_eval 安全地解析 Python 字面量
            parsed_list = ast.literal_eval(model_response_text)
            
            if isinstance(parsed_list, list):
                # (可选) 进一步验证列表内容
                if all(isinstance(item, tuple) and len(item) == 2 and 
                       isinstance(item[0], int) and isinstance(item[1], int) 
                       for item in parsed_list):
                    print(f"✅ 成功解析为坐标列表: {parsed_list}")
                    return parsed_list
                else:
                    print(f"⚠️ 模型返回了列表，但内容不是 (int, int) 元组: {parsed_list}")
                    return parsed_list # 仍然返回列表，但提示格式可能不完全正确
            else:
                print(f"⚠️ 模型返回了非列表格式: {model_response_text}")
                return model_response_text  # 返回原始文本
                
        except (ValueError, SyntaxError) as e:
            print(f"⚠️ 无法解析模型的回答为 Python 列表 (Error: {e})")
            return model_response_text  # 返回原始文本

    # except Exception as e:
    #     print(f"❌ ModelScope API 调用失败: {e}")
    #     return None


def get_geetest_data():
    """
    从 natfrp.com API 获取 gt 和 challenge 数据
    """
    try:
        with httpx.Client(headers=HEADERS, http2=True, timeout=10.0) as client:
            response = client.get(GEETEST_API_URL)
            response.raise_for_status()
            result = response.json()
            
            if "gt" in result and "challenge" in result:
                print(f"✅ 成功获取 geetest 数据: gt={result['gt']}, challenge={result['challenge']}")
                return {
                    "gt": result["gt"],
                    "challenge": result["challenge"]
                }
            else:
                print(f"⚠️ API 返回数据缺少 gt 或 challenge: {result}")
                return None
    except Exception as e:
        print(f"❌ 获取 geetest 数据失败: {e}")
        return None


# 从 API 获取 gt 和 challenge
data = get_geetest_data()
if not data:
    print("❌ 无法获取 geetest 数据，程序退出")
    exit(1)
if "gt" in data and "challenge" in data:
    crack = Crack(data["gt"], data["challenge"])
    crack.get_type()
    crack.get_c_s()
    crack.ajax()
    for retry in range(MAX_RETRIES):
        type, image = crack.get_pic(retry)
        t = time.time()
        if type == "nine":
            points = recognize_grid_captcha_with_qwen(image)
            # 让用户手动输入九宫格点击点，格式为用英文逗号分隔的x_y（如"1_2,3_1"），解析为points列表
            print(image)
            if points:
                a = []
                for x, y in points:
                    a.append(f"{x}_{y}")
                points = a
            else:
                print("⚠️ 未识别到坐标点")
                time.sleep(RETRY_DELAY)
                continue
        elif type == "icon":
            pass
        else:
            print("unsupported type")
            break
        wait_time = t + MIN_WAIT_TIME - time.time()
        if wait_time > 0:
            time.sleep(wait_time)
        res = eval(crack.verify(points))
        print(f"🔍 验证结果: {res}")
        
        if res.get("status") == "success" and res.get("data", {}).get("result") == "success":
            validate = res["data"]["validate"]
            print(f"✅ 验证成功! validate: {validate}")
            
            # 进行签到请求
            # 复制headers并添加content-type
            sign_headers = HEADERS.copy()
            sign_headers["content-type"] = "application/x-www-form-urlencoded"
            
            # 构造POST参数
            sign_data = {
                "geetest_challenge": data["challenge"],
                "geetest_validate": validate,
                "geetest_seccode": validate + "|jordan"
            }
            
            try:
                with httpx.Client(headers=sign_headers, http2=True, timeout=10.0) as client:
                    sign_response = client.post(SIGN_API_URL, data=sign_data)
                    sign_response.raise_for_status()
                    sign_result = sign_response.json()
                    
                    if sign_result.get("status") == "success":
                        print(f"🎉 签到成功: {sign_result}")
                    else:
                        print(f"⚠️ 签到失败: {sign_result}")
            except Exception as e:
                print(f"❌ 签到请求异常: {e}")
            
            break
        else:
            print(f"❌ 验证失败: {res.get('data', {}).get('result', 'unknown')}")
            print(f"⏳ 等待{RETRY_DELAY}秒后重试...")
        time.sleep(RETRY_DELAY)
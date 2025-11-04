# Sakura 签到自动化工具

这是一个用于 Sakura Frp (natfrp.com) 自动签到的 Python 脚本，集成了验证码识别和 AI 辅助功能。

## 功能特性

- 🤖 自动完成每日签到任务
- 🔐 智能验证码破解（基于 Geetest）
- 🧠 集成 ModelScope AI 模型进行图像识别
- 🔄 自动重试机制
- ⚙️ 灵活的配置文件支持

## 项目结构

```
.
├── crack.py          # 验证码破解核心模块
├── test.py           # 主程序入口
├── mousepath.json    # 鼠标轨迹数据
├── config.yml        # 配置文件（需自行创建）
└── README.md         # 项目说明文档
```

## 安装依赖

```bash
pip install httpx pyyaml openai cryptography
```

## 配置说明

在项目根目录创建 `config.yml` 文件，配置格式如下：

```yaml
# ModelScope API 配置
modelscope:
  api_key: "your-api-key-here"
  base_url: "https://api-inference.modelscope.cn/v1"
  model_name: "Qwen/Qwen2.5-VL-72B-Instruct"

# Cookie 配置
cookie: "your-cookie-here"

# API URL 配置
api_urls:
  geetest: "https://www.natfrp.com/cgi/v4/user/sign?gt"
  sign: "https://www.natfrp.com/cgi/v4/user/sign"

# 重试配置
retry:
  max_retries: 6
  retry_delay: 5
  min_wait_time: 2
```

### 配置项说明

- **modelscope.api_key**: ModelScope API 密钥
- **cookie**: 从浏览器获取的登录 Cookie
- **retry.max_retries**: 最大重试次数
- **retry.retry_delay**: 重试间隔（秒）

## 使用方法

1. 克隆或下载本项目
2. 安装所需依赖
3. 创建并配置 `config.yml` 文件
4. 运行主程序：

```bash
python test.py
```

## 注意事项

⚠️ **重要提示**

- 请勿分享您的 `config.yml` 文件，其中包含敏感信息（API 密钥、Cookie 等）
- Cookie 会定期过期，需要及时更新
- 本工具仅供学习交流使用，请遵守相关网站的使用条款
- 过度频繁的请求可能导致账号被限制

## 工作原理

1. 获取签到页面的验证码信息（Geetest）
2. 使用 AI 模型识别验证码中的图像内容
3. 模拟真实用户操作（包括鼠标轨迹）
4. 提交验证并完成签到
5. 失败时自动重试

## 技术栈

- **Python 3.x**
- **httpx**: HTTP 客户端
- **PyYAML**: 配置文件解析
- **cryptography**: 加密解密
- **OpenAI SDK**: AI 模型调用

## 许可证

本项目仅供学习研究使用。

## 免责声明

使用本工具造成的任何后果由使用者自行承担，开发者不承担任何责任。

---

**开发日期**: 2025年11月

import ssl
import os

ssl._create_default_https_context = ssl._create_unverified_context

# a2a-sdk v1.0 将 A2AClient 改名为 Client，hello_agents 还在用旧名，这里打补丁
import a2a.client
a2a.client.A2AClient = a2a.client.Client

from hello_agents import SimpleAgent, HelloAgentsLLM
from hello_agents.tools import A2ATool
from dotenv import load_dotenv
from openai import OpenAI
import httpx

load_dotenv()

# 创建禁用 SSL 验证的 HTTP 客户端
ssl_ctx = ssl.create_default_context()
ssl_ctx.check_hostname = False
ssl_ctx.verify_mode = ssl.CERT_NONE

http_client = httpx.Client(
    verify=ssl_ctx,
    headers={"X-Application-Name": "coordinator-agent"}
)

# 创建 OpenAI 客户端
openai_client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL"),
    http_client=http_client
)

# HelloAgentsLLM 内部会自建客户端，需手动替换为我们的 SSL 免验证客户端
llm = HelloAgentsLLM(model=os.getenv("LLM_MODEL", "gpt-5.2"))
llm._client = openai_client

# 创建协调者，并严厉警告它不准自己瞎编
coordinator = SimpleAgent(
    name="协调者", 
    llm=llm,
    system_prompt="你是一个协调者。对于用户的任何研究请求，你必须调用 'researcher' 工具来获取一手资料，绝对不能凭空自己回答。收到工具结果后，请把工具返回的 findings 和 sources 完整展示出来。"
)

researcher_tool = A2ATool(
    name="researcher",
    description="研究员Agent。必须传入 action 和 question 两个参数。action 固定为 'ask'，question 为你要研究的问题。",
    agent_url="http://localhost:5000"
)
coordinator.add_tool(researcher_tool)

# 再次运行
response = coordinator.run("请让研究员帮我研究AI在教育领域的应用")
print("\n🤖 协调者最终回复：")
print(response) 
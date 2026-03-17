import streamlit as st
import requests
import base64
from PIL import Image
import io

# 1. 页面基本配置
st.set_page_config(page_title="BridgeAI | 留学生助手", page_icon="🎓", layout="wide")

# 2. 安全加载 API Key
# 部署后请在 Streamlit Cloud 的 Settings -> Secrets 中添加 GEMINI_API_KEY
if "GEMINI_API_KEY" in st.secrets:
    API_KEY = st.secrets["GEMINI_API_KEY"]
else:
    API_KEY = st.sidebar.text_input("请输入 Gemini API Key", type="password", help="为了安全，建议在后台 Secrets 中配置")

MODEL_NAME = "gemini-2.0-flash" # 使用最新的稳定版模型

# 3. 核心处理逻辑
def call_bridge_engine(text, img_b64=None, mode="学术"):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_NAME}:generateContent?key={API_KEY}"
    
    # 结合你的 AI 与大气科学专业背景定制的系统指令
    system_prompt = (
        f"你是一位精通人工智能（AI）和大气科学的资深留学生导师。目前处于【{mode}】模式。\n"
        "任务要求：\n"
        "1. 如果是学术模式，请精准翻译术语（如 Transformer 译为变换器，而不是变形金刚）。\n"
        "2. 如果是视觉拆解，请逻辑清晰地解释图片中的图表或概念。\n"
        "3. 保持鼓励性的导师口吻，提供地道的学术表达建议。"
    )
    
    parts = [{"text": f"{system_prompt}\n\n待处理内容：\n{text}"}]
    if img_b64:
        parts.append({"inline_data": {"mime_type": "image/jpeg", "data": img_b64}})
    
    payload = {"contents": [{"parts": parts}]}
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()['candidates'][0]['content']['parts'][0]['text']
    except Exception as e:
        return f"❌ 发生错误：{str(e)}\n(请检查 API Key 是否有效或网络是否通畅)"

# 4. 界面设计
st.title("🎓 BridgeAI 留学生助手")
st.markdown("---")

with st.sidebar:
    st.header("⚙️ 配置中心")
    mode = st.selectbox("选择场景", ["学术论文 (润色/翻译)", "专业课讲义 (视觉拆解)", "生活社交 (地道表达)"])
    st.write("---")
    st.info("💡 提示：本版本已集成图片自动压缩技术，针对留学生校园网环境进行了优化。")

col_left, col_right = st.columns([1, 1])

with col_left:
    source_text = st.text_area("✍️ 在此输入需要处理的文字：", height=250, placeholder="粘贴论文段落、作业要求或想翻译的话...")
    uploaded_file = st.file_uploader("📸 上传图片/截图 (可选)：", type=['jpg', 'jpeg', 'png'])

if st.button("🚀 开始 Bridge"):
    if not API_KEY:
        st.error("请在侧边栏输入 API Key 以启动 AI。")
    else:
        with st.spinner("AI 导师正在全力解析中..."):
            img_b64 = None
            if uploaded_file:
                # 自动压缩图片逻辑，减少上传带宽压力
                img = Image.open(uploaded_file).convert("RGB")
                img.thumbnail((1200, 1200)) # 限制尺寸
                buf = io.BytesIO()
                img.save(buf, format="JPEG", quality=85) # 压缩质量
                img_b64 = base64.b64encode(buf.getvalue()).decode()
            
            answer = call_bridge_engine(source_text, img_b64, mode)
            
            with col_right:
                st.subheader("💡 解析结果")
                st.success("处理完成！")
                st.markdown(answer)

            

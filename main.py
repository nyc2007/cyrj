import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime
import hashlib
import io

# 确保data目录存在
if not os.path.exists('data'):
    os.makedirs('data')

# 确保用户数据目录存在
if not os.path.exists('data/user_data'):
    os.makedirs('data/user_data')

# 用户数据文件路径
USERS_FILE = 'data/users.json'
# 评分数据文件路径
RATINGS_FILE = 'data/ratings.json'

# 默认推荐事项数据
DEFAULT_ITEMS_CSV = """名称,时间,地点,过程记录,推荐指数,状态
参加开学典礼,,,,,todo
坐过校园巴士,,,,,todo
学会唱校歌,,,,,todo
参观一次校史馆,,,,,todo
与二校门合影,,,,,todo
认识校花“紫荆”,,,,,todo
主楼前看一次升旗仪式,,,,,todo
参加一次荧光夜跑,,,,,todo
在清华学堂学习,,,,,todo
体验一次音乐图书馆,,,,,todo
打卡网红教学楼,,,,,todo
在图书馆借书,,,,,todo
参加一次微沙龙,,,,,todo
体验图书馆单人研读间,,,,,todo
逛一次艺术博物馆,,,,,todo
看一场新清华学堂演出,,,,,todo
图书馆开馆前去排队,,,,,todo
拥有一件清华文化衫,,,,,todo
掌握在六教不迷路的技能,,,,,todo
逛百团大战,,,,,todo
使用水木汇报名一次活动,,,,,todo
逛紫荆雕塑苑,,,,,todo
在食堂吃到家乡菜,,,,,todo
在校园里晨读,,,,,todo
看一次《马兰花开》,,,,,todo
上一堂文化艺术课,,,,,todo
参加一次校园马拉松,,,,,todo
在学校里理发,,,,,todo
参加一二·九革命歌曲演唱会,,,,,todo
参加一次学术论坛,,,,,todo
自行车后座载过人,,,,,todo
去五道口聚餐,,,,,todo
吃过桃李的夜宵,,,,,todo
在陈道明游泳馆游泳,,,,,todo
预约图书馆的研讨间,,,,,todo
在清动圈打一次卡,,,,,todo
喝过清华酸奶,,,,,todo
上台做一次pre,,,,,todo
拥有一个清华小周边,,,,,todo
第一个到达早八的教室,,,,,todo
去天文台看星星,,,,,todo
吃过清华牌的麻辣香锅,,,,,todo
在大礼堂看电影,,,,,todo
和室友夜聊,,,,,todo
见过学堂路堵车奇观,,,,,todo
加入一个系体育队,,,,,todo
在紫操玩桌游,,,,,todo
去过学校健身房,,,,,todo
在综体看校园歌手大赛,,,,,todo
在图书馆自习到闭馆,,,,,todo
在宿舍一觉睡到自然醒,,,,,todo
看一次大先生演出,,,,,todo
在西操蓝色跑道上跑步,,,,,todo
参加一次劳动体验,,,,,todo
被乌鸦“眷顾”过,,,,,todo
踩着铃声进教室,,,,,todo
在荷塘边漫步,,,,,todo
去过科学馆,,,,,todo
喂过园子里的猫咪,,,,,todo
加入一个探臻社群,,,,,todo
在校内修过自行车,,,,,todo
参加过社工组织,,,,,todo
谈一场校园恋爱,,,,,todo
在清华刷过夜,,,,,todo
在情人坡散步,,,,,todo
在胜因院漫步,,,,,todo
组队参加一次知识竞赛,,,,,todo
和好友在园子里过生日,,,,,todo
被导师表扬,,,,,todo
饭卡失而复得,,,,,todo
见过凌晨四点的清华园,,,,,todo
参加社会实践,,,,,todo
拿过一次比赛第一,,,,,todo
拿一次奖学金,,,,,todo
看一次新年晚会,,,,,todo
拍一次清华路银杏,,,,,todo
和导师参与一场师生夜话,,,,,todo
在清华滑冰场滑冰,,,,,todo
在园子里打雪仗,,,,,todo
和朋友共赏清华初雪,,,,,todo
23点59分交上作业,,,,,todo
参加一次“清华缘”,,,,,todo
主动表白一次,,,,,todo
保持垃圾分类好习惯,,,,,todo
献一次血,,,,todo,todo
拥有超过30个院系的朋友,,,,,todo
成绩拿过A,,,,,todo
放假仍守在实验室,,,,,todo
在男/女生节收到礼物,,,,,todo
参加过校庆活动,,,,,todo
预约过学术之路工作室,,,,,todo
发表过学术论文,,,,,todo
和课题组同学一起锻炼过,,,,,todo
头发依然浓密,,,,,todo
在园子里拍过春夏秋冬,,,,,todo
参加一次毕业长跑,,,,,todo
和每堂课的老师合影,,,,,todo
读完20本书,,,,,todo
吃遍清华所有的食堂,,,,,todo
穿过院服拍毕业照,,,,,todo"""

# 初始化用户数据文件
def init_users_file():
    if not os.path.exists(USERS_FILE):
        # 创建默认用户（用户名: admin, 密码: admin123）
        default_users = {
            "admin": {
                "password": hashlib.sha256("admin123".encode()).hexdigest(),
                "name": "管理员"
            }
        }
        with open(USERS_FILE, 'w') as f:
            json.dump(default_users, f)

# 初始化评分数据文件
def init_ratings_file():
    if not os.path.exists(RATINGS_FILE):
        # 创建空的评分数据
        ratings_data = {}
        with open(RATINGS_FILE, 'w') as f:
            json.dump(ratings_data, f)

# 获取用户特定的数据文件路径
def get_user_data_file(username):
    return f'data/user_data/{username}_data.csv'

# 初始化用户数据文件（使用默认数据）
def init_user_data_file(username):
    user_file = get_user_data_file(username)
    if not os.path.exists(user_file):
        # 如果用户数据文件不存在，创建默认数据
        df = pd.read_csv(io.StringIO(DEFAULT_ITEMS_CSV))
        # 只保留需要的列
        df = df[['名称', '时间', '地点', '过程记录', '状态']]
        df.to_csv(user_file, index=False)

# 用户认证函数
def authenticate_user(username, password):
    try:
        with open(USERS_FILE, 'r') as f:
            users = json.load(f)
        
        if username in users:
            hashed_password = hashlib.sha256(password.encode()).hexdigest()
            if users[username]["password"] == hashed_password:
                # 认证成功后初始化用户数据文件
                init_user_data_file(username)
                return True, users[username]["name"]
    except FileNotFoundError:
        init_users_file()
        return authenticate_user(username, password)
    
    return False, ""

# 注册新用户
def register_user(username, password, name):
    try:
        # 确保用户文件存在
        if not os.path.exists(USERS_FILE):
            init_users_file()
            
        with open(USERS_FILE, 'r') as f:
            users = json.load(f)
        
        if username in users:
            return False, "用户名已存在"
        
        # 添加新用户
        users[username] = {
            "password": hashlib.sha256(password.encode()).hexdigest(),
            "name": name
        }
        
        with open(USERS_FILE, 'w') as f:
            json.dump(users, f)
        
        # 为新用户初始化数据文件
        init_user_data_file(username)
        
        return True, "注册成功"
    except Exception as e:
        return False, f"注册失败: {str(e)}"

# 保存用户评分
def save_user_rating(item_name, rating, state):
    try:
        # 确保评分文件存在
        if not os.path.exists(RATINGS_FILE):
            init_ratings_file()
            
        with open(RATINGS_FILE, 'r') as f:
            ratings_data = json.load(f)
        
        # 创建评分的唯一标识
        rating_key = f"{item_name}_{state}"
        
        # 如果该项目还没有评分记录，创建新的
        if rating_key not in ratings_data:
            ratings_data[rating_key] = {}
        
        # 保存当前用户的评分
        ratings_data[rating_key][st.session_state.current_user] = {
            "rating": rating,
            "user_name": st.session_state.current_user_name,
            "timestamp": datetime.now().isoformat()
        }
        
        with open(RATINGS_FILE, 'w') as f:
            json.dump(ratings_data, f)
            
    except Exception as e:
        st.error(f"保存评分失败: {str(e)}")

# 获取项目的平均评分
def get_average_rating(item_name, state):
    try:
        if not os.path.exists(RATINGS_FILE):
            return ""
        
        with open(RATINGS_FILE, 'r') as f:
            ratings_data = json.load(f)
        
        rating_key = f"{item_name}_{state}"
        
        if rating_key not in ratings_data or not ratings_data[rating_key]:
            return ""
        
        # 计算平均评分
        ratings = [float(data["rating"]) for data in ratings_data[rating_key].values() if data["rating"]]
        if ratings:
            avg_rating = sum(ratings) / len(ratings)
            return f"{avg_rating:.1f}"
        else:
            return ""
            
    except Exception as e:
        return ""

# 获取用户对特定项目的评分
def get_user_rating(item_name, state):
    try:
        if not os.path.exists(RATINGS_FILE):
            return ""
        
        with open(RATINGS_FILE, 'r') as f:
            ratings_data = json.load(f)
        
        rating_key = f"{item_name}_{state}"
        
        if rating_key in ratings_data and st.session_state.current_user in ratings_data[rating_key]:
            return ratings_data[rating_key][st.session_state.current_user]["rating"]
        
        return ""
    except Exception as e:
        return ""

# 主要负责绘制界面的部分
if __name__ == "__main__":
    st.set_page_config(
        page_title="My Tsinghua Homepage",
        page_icon="🎓",
        layout="wide",
    )

    # 初始化用户数据文件
    init_users_file()
    init_ratings_file()

    # 初始化session state
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'current_user' not in st.session_state:
        st.session_state.current_user = None
    if 'current_user_name' not in st.session_state:
        st.session_state.current_user_name = ""
    if 'show_register' not in st.session_state:
        st.session_state.show_register = False

    # 自定义CSS样式
    st.markdown("""
    <style>
    .big-title {
        color: #5c307d;
        text-align: center;
        font-size: 2.8em;
        margin-bottom: 5px;
        font-weight: bold;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    
    .subtitle {
        color: #8a4da3;
        font-size: 1.4em;
        margin-bottom: 30px;
        text-align: center;
        font-style: italic;
    }
    
    .task-card {
        background-color: #f8f9fa;
        border-radius: 12px;
        padding: 20px;
        margin: 12px 0;
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        border-left: 5px solid #5c307d;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    
    .task-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0,0,0,0.15);
    }
    
    .task-card-doing {
        border-left: 5px solid #ffc107;
        background-color: #fff8e1;
        background: linear-gradient(135deg, #fff8e1 0%, #ffffff 100%);
    }
    
    .task-card-done {
        border-left: 5px solid #28a745;
        background-color: #f0fff4;
        background: linear-gradient(135deg, #f0fff4 0%, #ffffff 100%);
    }
    
    .task-details {
        background-color: #e9ecef;
        border-radius: 10px;
        padding: 15px;
        margin-top: 15px;
        font-size: 0.95em;
        border-left: 3px solid #6c757d;
    }
    
    .progress-container {
        background: linear-gradient(135deg, #e9ecef 0%, #f8f9fa 100%);
        border-radius: 15px;
        padding: 25px;
        margin: 25px 0;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }
    
    .stats-card {
        background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
        border-radius: 15px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        border: 1px solid #e9ecef;
        transition: transform 0.2s ease;
    }
    
    .stats-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 6px 16px rgba(0,0,0,0.15);
    }
    
    .stats-number {
        font-size: 2.5em;
        font-weight: bold;
        color: #5c307d;
        margin: 10px 0;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.1);
    }
    
    .stats-label {
        color: #6c757d;
        font-size: 1.1em;
        font-weight: 500;
    }
    
    .confirm-box {
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        border-radius: 12px;
        padding: 20px;
        margin: 15px 0;
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
    }
    
    .sidebar-title {
        color: #5c307d;
        font-size: 1.4em;
        font-weight: bold;
        margin-bottom: 15px;
        padding-bottom: 10px;
        border-bottom: 2px solid #e9ecef;
    }
    
    .empty-state {
        text-align: center;
        color: #6c757d;
        padding: 60px 20px;
        font-style: italic;
        background-color: #f8f9fa;
        border-radius: 15px;
        margin: 20px 0;
    }
    
    .action-button {
        width: 100%;
        margin: 8px 0;
        padding: 12px;
        border-radius: 8px;
        font-weight: 500;
        transition: all 0.2s ease;
    }
    
    .action-button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
    }
    
    .search-box {
        margin-bottom: 25px;
        padding: 15px;
        background-color: #f8f9fa;
        border-radius: 10px;
    }
    
    .detail-input {
        margin-bottom: 10px;
    }
    
    .process-record {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
        padding: 15px;
        border-radius: 8px;
        margin-top: 12px;
        font-size: 0.95em;
    }
    
    .rating-container {
        background-color: #fff3cd;
        border-radius: 10px;
        padding: 15px;
        margin-top: 15px;
        border-left: 4px solid #ffc107;
    }
    
    .star-rating {
        color: #ffc107;
        font-size: 1.4em;
        cursor: pointer;
        transition: transform 0.1s ease;
        margin: 0 2px;
    }
    
    .star-rating:hover {
        transform: scale(1.2);
    }
    
    .star-rating-gray {
        color: #ddd;
        font-size: 1.4em;
        cursor: pointer;
        transition: transform 0.1s ease;
        margin: 0 2px;
    }
    
    .star-rating-gray:hover {
        transform: scale(1.2);
    }
    
    .avg-rating {
        color: #5c307d;
        font-weight: bold;
    }
    
    .rating-column {
        text-align: center;
        padding: 15px;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    
    .stars-display {
        font-size: 1.6em;
        color: #ffc107;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.1);
    }
    
    .rating-stars {
        font-size: 2em;
        text-align: center;
        margin: 15px 0;
        padding: 10px;
    }
    
    .event-rating {
        font-size: 1.3em;
        color: #ffc107;
        text-align: center;
        margin: 8px 0;
        font-weight: bold;
    }
    
    .header-cell {
        font-weight: bold;
        color: #5c307d;
        font-size: 1.1em;
        padding: 15px;
        text-align: center;
        background-color: #f8f9fa;
        border-radius: 8px;
        margin: 5px;
    }
    
    .tab-header {
        background: linear-gradient(135deg, #5c307d 0%, #8a4da3 100%);
        color: white;
        padding: 15px;
        border-radius: 10px;
        margin-bottom: 20px;
        text-align: center;
        font-weight: bold;
        font-size: 1.3em;
    }
    
    .progress-text {
        text-align: center;
        font-size: 1.1em;
        color: #5c307d;
        font-weight: 500;
        margin-top: 10px;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
        border-radius: 12px;
        padding: 15px;
        box-shadow: 0 3px 8px rgba(0,0,0,0.1);
        margin: 10px 0;
    }
    
    .metric-label {
        color: #6c757d;
        font-size: 0.9em;
        margin-bottom: 5px;
    }
    
    .metric-value {
        font-size: 1.4em;
        font-weight: bold;
        color: #5c307d;
    }
    
    /* 白色按钮样式 */
    .white-button {
        background-color: white !important;
        color: #5c307d !important;
        border: 2px solid #5c307d !important;
    }
    
    .white-button:hover {
        background-color: #f0f0f0 !important;
        border-color: #8a4da3 !important;
    }
    
    .white-button-primary {
        background-color: white !important;
        color: #5c307d !important;
        border: 2px solid #5c307d !important;
        font-weight: bold !important;
    }
    
    .white-button-primary:hover {
        background-color: #f8f0ff !important;
        border-color: #8a4da3 !important;
        box-shadow: 0 4px 8px rgba(92, 48, 125, 0.2) !important;
    }
    
    /* 侧边栏添加按钮特殊样式 */
    .sidebar-add-button {
        background-color: white !important;
        color: #5c307d !important;
        border: 2px solid #5c307d !important;
        font-weight: bold !important;
        padding: 15px !important;
        font-size: 1.1em !important;
    }
    
    .sidebar-add-button:hover {
        background-color: #f8f0ff !important;
        border-color: #8a4da3 !important;
        box-shadow: 0 4px 12px rgba(92, 48, 125, 0.3) !important;
    }
    
    /* 详情按钮样式 */
    .detail-btn {
        background-color: #6c757d !important;
        color: white !important;
        border: none !important;
    }
    
    .detail-btn:hover {
        background-color: #5a6268 !important;
        transform: translateY(-1px);
    }
    
    /* 登录页面样式 */
    .login-container {
        max-width: 400px;
        margin: 0 auto;
        padding: 30px;
        background: white;
        border-radius: 15px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        text-align: center;
    }
    
    .login-title {
        color: #5c307d;
        margin-bottom: 30px;
        font-size: 2em;
        font-weight: bold;
    }
    
    .user-info {
        background-color: #f8f9fa;
        padding: 15px;
        border-radius: 10px;
        margin-bottom: 20px;
        text-align: center;
    }
    
    .logout-btn {
        background-color: #dc3545 !important;
        color: white !important;
    }
    
    .logout-btn:hover {
        background-color: #c82333 !important;
    }
    </style>
    """, unsafe_allow_html=True)

    # 登录/注册页面
    if not st.session_state.logged_in:
        st.markdown('<h1 class="big-title">🎓 清华美好小事记录</h1>', unsafe_allow_html=True)
        st.markdown('<p class="subtitle">请登录后开始记录你的清华时光</p>', unsafe_allow_html=True)
        
        # 切换登录/注册
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔑 登录" if not st.session_state.show_register else "🔙 返回登录", use_container_width=True):
                st.session_state.show_register = not st.session_state.show_register
                st.rerun()
        
        with col2:
            if st.button("📝 注册新用户", use_container_width=True, disabled=st.session_state.show_register):
                st.session_state.show_register = True
                st.rerun()
        
        st.markdown('<div class="login-container">', unsafe_allow_html=True)
        
        if st.session_state.show_register:
            st.markdown('<h2 class="login-title">📝 用户注册</h2>', unsafe_allow_html=True)
            with st.form("register_form"):
                reg_username = st.text_input("用户名", placeholder="请输入用户名")
                reg_name = st.text_input("姓名", placeholder="请输入您的姓名")
                reg_password = st.text_input("密码", type="password", placeholder="请输入密码")
                reg_confirm_password = st.text_input("确认密码", type="password", placeholder="请再次输入密码")
                
                if st.form_submit_button("注册", use_container_width=True):
                    if not reg_username or not reg_name or not reg_password:
                        st.error("请填写所有字段")
                    elif reg_password != reg_confirm_password:
                        st.error("两次输入的密码不一致")
                    elif len(reg_password) < 6:
                        st.error("密码长度至少6位")
                    else:
                        success, message = register_user(reg_username, reg_password, reg_name)
                        if success:
                            st.success(message)
                            st.session_state.show_register = False
                            st.rerun()
                        else:
                            st.error(message)
        else:
            st.markdown('<h2 class="login-title">🔑 用户登录</h2>', unsafe_allow_html=True)
            with st.form("login_form"):
                username = st.text_input("用户名", placeholder="请输入用户名")
                password = st.text_input("密码", type="password", placeholder="请输入密码")
                
                if st.form_submit_button("登录", use_container_width=True):
                    if not username or not password:
                        st.error("请输入用户名和密码")
                    else:
                        authenticated, user_name = authenticate_user(username, password)
                        if authenticated:
                            st.session_state.logged_in = True
                            st.session_state.current_user = username
                            st.session_state.current_user_name = user_name
                            st.success(f"欢迎，{user_name}！")
                            st.rerun()
                        else:
                            st.error("用户名或密码错误")
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 显示默认账户信息
        with st.expander("ℹ️ 默认账户信息", expanded=False):
            st.info("默认管理员账户:\n- 用户名: admin\n- 密码: admin123")
        
        st.stop()

    # 主应用界面（已登录）
    st.markdown(f'<h1 class="big-title">🎓 在清华必做的100件美好小事</h1>', unsafe_allow_html=True)
    st.markdown(f'<p class="subtitle">欢迎，{st.session_state.current_user_name}！记录你的清华时光，完成每一个小确幸</p>', unsafe_allow_html=True)

    # 用户信息和登出按钮
    user_col1, user_col2 = st.columns([4, 1])
    with user_col1:
        st.markdown(f'<div class="user-info">当前用户: <strong>{st.session_state.current_user_name}</strong> ({st.session_state.current_user})</div>', unsafe_allow_html=True)
    with user_col2:
        if st.button("🚪 登出", use_container_width=True, type="secondary"):
            st.session_state.logged_in = False
            st.session_state.current_user = None
            st.session_state.current_user_name = ""
            st.rerun()

    # 确保DataFrame包含必要列并处理缺失值的函数
    def ensure_columns(df):
        """确保DataFrame包含所有必要的列，并处理缺失值"""
        required_columns = ['名称', '时间', '地点', '过程记录', '状态']
        for col in required_columns:
            if col not in df.columns:
                df[col] = '' if col != '状态' else 'todo'  # 默认状态为todo
        # 填充可能存在的NaN值
        for col in required_columns[1:]:  # 除了名称列外的所有列
            if col != '状态':
                df[col] = df[col].fillna('')
            else:
                df[col] = df[col].fillna('todo')
        return df

    # 重新加载用户数据的函数
    def load_user_data():
        try:
            user_file = get_user_data_file(st.session_state.current_user)
            if os.path.exists(user_file):
                df = pd.read_csv(user_file)
                df = ensure_columns(df)
                return df
            else:
                # 如果用户文件不存在，初始化并返回默认数据
                init_user_data_file(st.session_state.current_user)
                df = pd.read_csv(user_file)
                df = ensure_columns(df)
                return df
        except Exception as e:
            st.error(f"加载用户数据出错: {str(e)}")
            empty_df = pd.DataFrame(columns=['名称', '时间', '地点', '过程记录', '状态'])
            return empty_df.copy()

    # 保存用户数据的函数
    def save_user_data(df):
        # 确保包含所有必要的列并处理缺失值
        df = ensure_columns(df)
        user_file = get_user_data_file(st.session_state.current_user)
        df.to_csv(user_file, index=False)

    # 更新项目状态的函数（只更新当前用户的数据）
    def update_item_state(item_name, new_state):
        df = load_user_data()
        # 找到项目并更新状态
        df.loc[df['名称'] == item_name, '状态'] = new_state
        save_user_data(df)
        return df

    # 保存详情信息的函数（只保存当前用户的数据）
    def save_task_details(item_name, time_info, location_info, process_info):
        df = load_user_data()
        # 处理None值
        time_info = time_info if time_info is not None else ''
        location_info = location_info if location_info is not None else ''
        process_info = process_info if process_info is not None else ''
        
        # 更新项目详情
        df.loc[df['名称'] == item_name, '时间'] = str(time_info)
        df.loc[df['名称'] == item_name, '地点'] = str(location_info)
        df.loc[df['名称'] == item_name, '过程记录'] = str(process_info)
            
        save_user_data(df)

    # 添加新事项到用户的个人数据中
    def add_new_item_to_user(item_name):
        df = load_user_data()
        # 检查是否已存在
        if item_name not in df['名称'].values:
            # 添加新项目，状态默认为todo
            new_row = pd.DataFrame({'名称': [item_name], '时间': [''], '地点': [''], '过程记录': [''], '状态': ['todo']})
            df = pd.concat([df, new_row], ignore_index=True)
            save_user_data(df)
            return True
        return False

    # 显示星级评分的函数
    def display_stars_static(avg_rating_str):
        """显示静态星级评分"""
        try:
            if avg_rating_str:
                rating_float = float(avg_rating_str)
                full_stars = int(rating_float)
                half_star = 1 if (rating_float - full_stars) >= 0.5 else 0
                empty_stars = 5 - full_stars - half_star
                
                stars = '★' * full_stars + ('☆' if half_star else '') + '☆' * empty_stars
                return f'<span class="stars-display">{stars}</span><br><span style="font-size:0.9em;color:#6c757d;">({rating_float:.1f}星)</span>'
            else:
                return '<span class="stars-display">☆☆☆☆☆</span><br><span style="font-size:0.9em;color:#6c757d;">(未评分)</span>'
        except:
            return '<span class="stars-display">☆☆☆☆☆</span><br><span style="font-size:0.9em;color:#6c757d;">(未评分)</span>'

    # 显示进度统计
    df = load_user_data()
    todo_count = len(df[df['状态'] == 'todo'])
    doing_count = len(df[df['状态'] == 'doing'])
    done_count = len(df[df['状态'] == 'done'])
    total_count = len(df)
    
    if total_count > 0:
        progress_percent = done_count / total_count if total_count > 0 else 0
        
        # 美化的进度统计区域
        st.markdown('<div class="progress-container">', unsafe_allow_html=True)
        
        # 进度统计卡片
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f"""
            <div class="stats-card">
                <div class="stats-label">📋 待探索</div>
                <div class="stats-number">{todo_count}</div>
                <div style="color:#6c757d;font-size:0.9em;">件美好小事</div>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown(f"""
            <div class="stats-card">
                <div class="stats-label">🚀 探索ing</div>
                <div class="stats-number">{doing_count}</div>
                <div style="color:#6c757d;font-size:0.9em;">件正在进行</div>
            </div>
            """, unsafe_allow_html=True)
        with col3:
            st.markdown(f"""
            <div class="stats-card">
                <div class="stats-label">🏆 已完成</div>
                <div class="stats-number">{done_count}</div>
                <div style="color:#6c757d;font-size:0.9em;">件美好回忆</div>
            </div>
            """, unsafe_allow_html=True)
        
        # 进度条
        st.progress(progress_percent)
        st.markdown(f'<div class="progress-text">🎉 当前已完成 {done_count} / {total_count} 项 ({int(progress_percent*100)}%)</div>', unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)

    # 侧边栏添加新事项功能
    with st.sidebar:
        st.markdown('<p class="sidebar-title">✨ 新增事项</p>', unsafe_allow_html=True)
        new_item = st.text_input("请输入一个新的清华小确幸：", placeholder="比如：参观图书馆、看一场话剧...")
        if st.button("➕ 添加到待探索", use_container_width=True, key="sidebar_add_button"):
            if new_item.strip():
                if add_new_item_to_user(new_item):
                    st.success(f"'{new_item}' 已加入你的待探索列表！")
                    st.rerun()
                else:
                    st.warning("该事项已存在！")
            else:
                st.warning("请输入有效的内容哦～")
        
        st.divider()
        st.markdown('<p class="sidebar-title">📊 统计信息</p>', unsafe_allow_html=True)
        
        # 美化的统计指标
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">总事项数</div>
            <div class="metric-value">{total_count}</div>
        </div>
        """, unsafe_allow_html=True)
        
        completion_rate = int(progress_percent*100) if total_count > 0 else 0
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">完成率</div>
            <div class="metric-value">{completion_rate}%</div>
        </div>
        """, unsafe_allow_html=True)

    tab_todothings, tab_doingthings, tab_donethings = st.tabs(["📋 待探索","🚀 探索ing", "🏆 已探索"])

    with tab_todothings:
        st.markdown('<div class="tab-header">📋 待探索事项</div>', unsafe_allow_html=True)
        df = load_user_data()
        
        # 只显示状态为todo的项目
        todo_df = df[df['状态'] == 'todo']
        
        # 添加搜索功能
        search_query_todo = st.text_input("🔍 搜索待探索事项", key="search_todo", placeholder="输入关键词搜索...")
        
        # 根据搜索结果过滤数据
        if search_query_todo.strip():
            filtered_todo_df = todo_df[todo_df['名称'].str.contains(search_query_todo, case=False, na=False)]
            st.caption(f"找到 {len(filtered_todo_df)} 个匹配结果")
        else:
            filtered_todo_df = todo_df
        
        if len(filtered_todo_df) > 0:
            # 显示表头（4列布局：事项名称、详情记录、推荐指数、操作）
            header_cols = st.columns([4, 1, 1, 1])
            with header_cols[0]:
                st.markdown('<div class="header-cell">事项名称</div>', unsafe_allow_html=True)
            with header_cols[1]:
                st.markdown('<div class="header-cell">详情记录</div>', unsafe_allow_html=True)
            with header_cols[2]:
                st.markdown('<div class="header-cell">推荐指数</div>', unsafe_allow_html=True)
            with header_cols[3]:
                st.markdown('<div class="header-cell">操作</div>', unsafe_allow_html=True)
            
            for i in range(len(filtered_todo_df)):
                # 获取项目名称
                item_name = filtered_todo_df.iloc[i]['名称']
                
                with st.container():
                    # 4列布局
                    task_cols = st.columns([4, 1, 1, 1])
                    with task_cols[0]:
                        st.markdown(f"""
                        <div class="task-card">
                            <strong>{i+1}. {item_name}</strong>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # 显示已保存的简要详情信息
                        current_time = filtered_todo_df.iloc[i].get('时间', '')
                        current_location = filtered_todo_df.iloc[i].get('地点', '')
                        
                        # 确保不是NaN
                        current_time = '' if pd.isna(current_time) else str(current_time)
                        current_location = '' if pd.isna(current_location) else str(current_location)
                        
                        # 显示简要信息
                        brief_info = []
                        if current_time:
                            brief_info.append(f"⏰ {current_time}")
                        if current_location:
                            brief_info.append(f"📍 {current_location}")
                        
                        if brief_info:
                            brief_html = '<div style="margin-top: 10px; font-size: 0.9em; color: #6c757d;">' + ' | '.join(brief_info) + '</div>'
                            st.markdown(brief_html, unsafe_allow_html=True)
                            
                    with task_cols[1]:
                        # 详情记录按钮（单独成列）
                        if st.button("📝 详情", key=f"detail_btn_todo_{i}_{item_name}", use_container_width=True, type="secondary"):
                            # 使用session state来控制modal显示
                            st.session_state[f"show_detail_modal_todo_{i}_{item_name}"] = True
                    
                    with task_cols[2]:
                        # 显示评分（平均评分）
                        avg_rating = get_average_rating(item_name, "todo")
                        st.markdown(f'<div class="rating-column">{display_stars_static(avg_rating)}</div>', unsafe_allow_html=True)
                    
                    with task_cols[3]:
                        # 检查是否显示确认对话框
                        confirm_key = f"confirm_todo_{i}_{item_name}"
                        if st.session_state.get(confirm_key, False):
                            # 显示确认对话框
                            with st.container():
                                st.markdown('<div class="confirm-box">', unsafe_allow_html=True)
                                st.warning("确认开始探索？")
                                col_yes, col_no = st.columns(2)
                                with col_yes:
                                    if st.button("✅ 确定", key=f"confirm_yes_{confirm_key}", use_container_width=True):
                                        # 更新状态到doing
                                        update_item_state(item_name, "doing")
                                        st.success(f"已将 '{item_name}' 移动到探索ing状态")
                                        # 重置确认状态
                                        st.session_state[confirm_key] = False
                                        st.rerun()
                                with col_no:
                                    if st.button("❌ 取消", key=f"confirm_no_{confirm_key}", use_container_width=True):
                                        # 取消操作
                                        st.session_state[confirm_key] = False
                                        st.rerun()
                                st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            # 显示正常的按钮（白色按钮）
                            if st.button("🚀 开始探索", key=f"todo_btn_{i}_{item_name}", use_container_width=True, type="secondary"):
                                # 设置确认状态
                                st.session_state[confirm_key] = True
                                st.rerun()
                    
                    # 检查是否需要显示详情modal
                    if st.session_state.get(f"show_detail_modal_todo_{i}_{item_name}", False):
                        with st.expander("📝 详情记录", expanded=True):
                            st.markdown(f"### {item_name}", unsafe_allow_html=True)
                            
                            # 获取当前的详情信息
                            current_time = filtered_todo_df.iloc[i].get('时间', '')
                            current_location = filtered_todo_df.iloc[i].get('地点', '')
                            current_process = filtered_todo_df.iloc[i].get('过程记录', '')
                            
                            # 确保不是NaN
                            current_time = '' if pd.isna(current_time) else str(current_time)
                            current_location = '' if pd.isna(current_location) else str(current_location)
                            current_process = '' if pd.isna(current_process) else str(current_process)
                            
                            time_input = st.text_input("⏰ 时间", value=current_time, key=f"modal_time_todo_{i}_{item_name}", placeholder="例如：2024-01-01 14:00")
                            location_input = st.text_input("📍 地点", value=current_location, key=f"modal_location_todo_{i}_{item_name}", placeholder="例如：清华大学图书馆")
                            process_input = st.text_area("📖 过程记录", value=current_process, key=f"modal_process_todo_{i}_{item_name}", placeholder="记录你的探索过程、感受和体验...", height=120)
                            
                            # 评分功能
                            st.markdown("---")
                            st.markdown("#### ⭐ 为此事项评分")
                            current_user_rating = get_user_rating(item_name, "todo")
                            rating_options = ['', '1', '2', '3', '4', '5']
                            rating_labels = ['未评分', '1星', '2星', '3星', '4星', '5星']
                            rating_index = rating_options.index(current_user_rating) if current_user_rating in rating_options else 0
                            
                            user_rating = st.radio("选择评分", 
                                                 options=rating_options,
                                                 index=rating_index,
                                                 format_func=lambda x: rating_labels[rating_options.index(x)],
                                                 key=f"modal_rating_radio_todo_{i}_{item_name}",
                                                 horizontal=True)
                            
                            col_save, col_close = st.columns(2)
                            with col_save:
                                if st.button("💾 保存详情", key=f"modal_save_details_todo_{i}_{item_name}", use_container_width=True):
                                    save_task_details(item_name, time_input, location_input, process_input)
                                    if user_rating:  # 保存评分
                                        save_user_rating(item_name, user_rating, "todo")
                                    st.success("详情信息已保存！")
                                    st.session_state[f"show_detail_modal_todo_{i}_{item_name}"] = False
                                    st.rerun()
                            with col_close:
                                if st.button("❌ 关闭", key=f"modal_close_todo_{i}_{item_name}", use_container_width=True):
                                    st.session_state[f"show_detail_modal_todo_{i}_{item_name}"] = False
                                    st.rerun()
        else:
            if search_query_todo.strip():
                st.markdown('<div class="empty-state">🔍 未找到匹配的事项</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="empty-state">✨ 暂无待探索的事件，快去添加一些吧！</div>', unsafe_allow_html=True)

    with tab_doingthings:
        st.markdown('<div class="tab-header">🚀 正在探索的事项</div>', unsafe_allow_html=True)
        df = load_user_data()
        
        # 只显示状态为doing的项目
        doing_df = df[df['状态'] == 'doing']
        
        # 添加搜索功能
        search_query_doing = st.text_input("🔍 搜索进行中的事项", key="search_doing", placeholder="输入关键词搜索...")
        
        # 根据搜索结果过滤数据
        if search_query_doing.strip():
            filtered_doing_df = doing_df[doing_df['名称'].str.contains(search_query_doing, case=False, na=False)]
            st.caption(f"找到 {len(filtered_doing_df)} 个匹配结果")
        else:
            filtered_doing_df = doing_df
        
        if len(filtered_doing_df) > 0:
            # 显示表头（4列布局：事项名称、详情记录、推荐指数、操作）
            header_cols = st.columns([4, 1, 1, 1])
            with header_cols[0]:
                st.markdown('<div class="header-cell">事项名称</div>', unsafe_allow_html=True)
            with header_cols[1]:
                st.markdown('<div class="header-cell">详情记录</div>', unsafe_allow_html=True)
            with header_cols[2]:
                st.markdown('<div class="header-cell">推荐指数</div>', unsafe_allow_html=True)
            with header_cols[3]:
                st.markdown('<div class="header-cell">操作</div>', unsafe_allow_html=True)
            
            for i in range(len(filtered_doing_df)):
                # 获取项目名称
                item_name = filtered_doing_df.iloc[i]['名称']
                
                with st.container():
                    # 4列布局
                    task_cols = st.columns([4, 1, 1, 1])
                    with task_cols[0]:
                        st.markdown(f"""
                        <div class="task-card task-card-doing">
                            <strong>{i+1}. {item_name}</strong>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # 显示已保存的简要详情信息
                        current_time = filtered_doing_df.iloc[i].get('时间', '')
                        current_location = filtered_doing_df.iloc[i].get('地点', '')
                        
                        # 确保不是NaN
                        current_time = '' if pd.isna(current_time) else str(current_time)
                        current_location = '' if pd.isna(current_location) else str(current_location)
                        
                        # 显示简要信息
                        brief_info = []
                        if current_time:
                            brief_info.append(f"⏰ {current_time}")
                        if current_location:
                            brief_info.append(f"📍 {current_location}")
                        
                        if brief_info:
                            brief_html = '<div style="margin-top: 10px; font-size: 0.9em; color: #6c757d;">' + ' | '.join(brief_info) + '</div>'
                            st.markdown(brief_html, unsafe_allow_html=True)
                            
                    with task_cols[1]:
                        # 详情记录按钮（单独成列）
                        if st.button("📝 详情", key=f"detail_btn_doing_{i}_{item_name}", use_container_width=True, type="secondary"):
                            # 使用session state来控制modal显示
                            st.session_state[f"show_detail_modal_doing_{i}_{item_name}"] = True
                    
                    with task_cols[2]:
                        # 显示评分（平均评分）
                        avg_rating = get_average_rating(item_name, "doing")
                        st.markdown(f'<div class="rating-column">{display_stars_static(avg_rating)}</div>', unsafe_allow_html=True)
                    
                    with task_cols[3]:
                        # 检查是否显示确认对话框
                        confirm_key = f"confirm_doing_{i}_{item_name}"
                        if st.session_state.get(confirm_key, False):
                            # 显示确认对话框
                            with st.container():
                                st.markdown('<div class="confirm-box">', unsafe_allow_html=True)
                                st.warning("确认已完成此事项？")
                                col_yes, col_no = st.columns(2)
                                with col_yes:
                                    if st.button("✅ 确定", key=f"confirm_yes_{confirm_key}", use_container_width=True):
                                        # 更新状态到done
                                        update_item_state(item_name, "done")
                                        st.success(f"🎉 恭喜完成 '{item_name}'！")
                                        # 重置确认状态
                                        st.session_state[confirm_key] = False
                                        st.rerun()
                                with col_no:
                                    if st.button("❌ 取消", key=f"confirm_no_{confirm_key}", use_container_width=True):
                                        # 取消操作
                                        st.session_state[confirm_key] = False
                                        st.rerun()
                                st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            # 显示正常的按钮（白色按钮）
                            if st.button("✅ 确定完成", key=f"doing_btn_{i}_{item_name}", use_container_width=True, type="secondary"):
                                # 设置确认状态
                                st.session_state[confirm_key] = True
                                st.rerun()
                    
                    # 检查是否需要显示详情modal
                    if st.session_state.get(f"show_detail_modal_doing_{i}_{item_name}", False):
                        with st.expander("📝 详情记录", expanded=True):
                            st.markdown(f"### {item_name}", unsafe_allow_html=True)
                            
                            # 获取当前的详情信息
                            current_time = filtered_doing_df.iloc[i].get('时间', '')
                            current_location = filtered_doing_df.iloc[i].get('地点', '')
                            current_process = filtered_doing_df.iloc[i].get('过程记录', '')
                            
                            # 确保不是NaN
                            current_time = '' if pd.isna(current_time) else str(current_time)
                            current_location = '' if pd.isna(current_location) else str(current_location)
                            current_process = '' if pd.isna(current_process) else str(current_process)
                            
                            time_input = st.text_input("⏰ 时间", value=current_time, key=f"modal_time_doing_{i}_{item_name}", placeholder="例如：2024-01-01 14:00")
                            location_input = st.text_input("📍 地点", value=current_location, key=f"modal_location_doing_{i}_{item_name}", placeholder="例如：清华大学图书馆")
                            process_input = st.text_area("📖 过程记录", value=current_process, key=f"modal_process_doing_{i}_{item_name}", placeholder="记录你的探索过程、感受和体验...", height=120)
                            
                            # 评分功能
                            st.markdown("---")
                            st.markdown("#### ⭐ 为此事项评分")
                            current_user_rating = get_user_rating(item_name, "doing")
                            rating_options = ['', '1', '2', '3', '4', '5']
                            rating_labels = ['未评分', '1星', '2星', '3星', '4星', '5星']
                            rating_index = rating_options.index(current_user_rating) if current_user_rating in rating_options else 0
                            
                            user_rating = st.radio("选择评分", 
                                                 options=rating_options,
                                                 index=rating_index,
                                                 format_func=lambda x: rating_labels[rating_options.index(x)],
                                                 key=f"modal_rating_radio_doing_{i}_{item_name}",
                                                 horizontal=True)
                            
                            col_save, col_close = st.columns(2)
                            with col_save:
                                if st.button("💾 保存详情", key=f"modal_save_details_doing_{i}_{item_name}", use_container_width=True):
                                    save_task_details(item_name, time_input, location_input, process_input)
                                    if user_rating:  # 保存评分
                                        save_user_rating(item_name, user_rating, "doing")
                                    st.success("详情信息已保存！")
                                    st.session_state[f"show_detail_modal_doing_{i}_{item_name}"] = False
                                    st.rerun()
                            with col_close:
                                if st.button("❌ 关闭", key=f"modal_close_doing_{i}_{item_name}", use_container_width=True):
                                    st.session_state[f"show_detail_modal_doing_{i}_{item_name}"] = False
                                    st.rerun()
        else:
            if search_query_doing.strip():
                st.markdown('<div class="empty-state">🔍 未找到匹配的事项</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="empty-state">🚀 暂无正在探索的事件</div>', unsafe_allow_html=True)

    with tab_donethings:
        st.markdown('<div class="tab-header">🏆 已完成的事项</div>', unsafe_allow_html=True)
        df = load_user_data()
        
        # 只显示状态为done的项目
        done_df = df[df['状态'] == 'done']
        
        # 添加搜索功能
        search_query_done = st.text_input("🔍 搜索已完成事项", key="search_done", placeholder="输入关键词搜索...")
        
        # 根据搜索结果过滤数据
        if search_query_done.strip():
            filtered_done_df = done_df[done_df['名称'].str.contains(search_query_done, case=False, na=False)]
            st.caption(f"找到 {len(filtered_done_df)} 个匹配结果")
        else:
            filtered_done_df = done_df
        
        if len(filtered_done_df) > 0:
            # 显示表头（4列布局：事项名称、详情记录、推荐指数、操作）
            header_cols = st.columns([4, 1, 1, 1])
            with header_cols[0]:
                st.markdown('<div class="header-cell">事项名称</div>', unsafe_allow_html=True)
            with header_cols[1]:
                st.markdown('<div class="header-cell">详情记录</div>', unsafe_allow_html=True)
            with header_cols[2]:
                st.markdown('<div class="header-cell">推荐指数</div>', unsafe_allow_html=True)
            with header_cols[3]:
                st.markdown('<div class="header-cell">操作</div>', unsafe_allow_html=True)
            
            # 添加清空已完成事项的功能
            if st.button("🗑️ 清空所有已完成事项", key="clear_all_done", use_container_width=True, type="secondary"):
                # 将所有已完成事项的状态改为todo
                df.loc[df['状态'] == 'done', '状态'] = 'todo'
                save_user_data(df)
                st.success("已将所有已完成事项移回待探索！")
                st.rerun()
            
            for i in range(len(filtered_done_df)):
                # 获取项目名称
                item_name = filtered_done_df.iloc[i]['名称']
                
                with st.container():
                    # 4列布局
                    task_cols = st.columns([4, 1, 1, 1])
                    with task_cols[0]:
                        st.markdown(f"""
                        <div class="task-card task-card-done">
                            <strong>{i+1}. {item_name}</strong>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # 显示已保存的简要详情信息
                        current_time = filtered_done_df.iloc[i].get('时间', '')
                        current_location = filtered_done_df.iloc[i].get('地点', '')
                        
                        # 确保不是NaN
                        current_time = '' if pd.isna(current_time) else str(current_time)
                        current_location = '' if pd.isna(current_location) else str(current_location)
                        
                        # 显示简要信息
                        brief_info = []
                        if current_time:
                            brief_info.append(f"⏰ {current_time}")
                        if current_location:
                            brief_info.append(f"📍 {current_location}")
                        
                        if brief_info:
                            brief_html = '<div style="margin-top: 10px; font-size: 0.9em; color: #6c757d;">' + ' | '.join(brief_info) + '</div>'
                            st.markdown(brief_html, unsafe_allow_html=True)
                            
                    with task_cols[1]:
                        # 详情记录按钮（单独成列）
                        if st.button("📝 详情", key=f"detail_btn_done_{i}_{item_name}", use_container_width=True, type="secondary"):
                            # 使用session state来控制modal显示
                            st.session_state[f"show_detail_modal_done_{i}_{item_name}"] = True
                    
                    with task_cols[2]:
                        # 显示评分（平均评分）
                        avg_rating = get_average_rating(item_name, "done")
                        st.markdown(f'<div class="rating-column">{display_stars_static(avg_rating)}</div>', unsafe_allow_html=True)
                    
                    with task_cols[3]:
                        # 检查是否显示确认对话框
                        confirm_key = f"confirm_done_{i}_{item_name}"
                        if st.session_state.get(confirm_key, False):
                            # 显示确认对话框
                            with st.container():
                                st.markdown('<div class="confirm-box">', unsafe_allow_html=True)
                                st.warning("确认将此事项移回待探索？")
                                col_yes, col_no = st.columns(2)
                                with col_yes:
                                    if st.button("✅ 确定", key=f"confirm_yes_{confirm_key}", use_container_width=True):
                                        # 更新状态到todo
                                        update_item_state(item_name, "todo")
                                        st.success(f"🎉 已将 '{item_name}' 移回待探索！")
                                        # 重置确认状态
                                        st.session_state[confirm_key] = False
                                        st.rerun()
                                with col_no:
                                    if st.button("❌ 取消", key=f"confirm_no_{confirm_key}", use_container_width=True):
                                        # 取消操作
                                        st.session_state[confirm_key] = False
                                        st.rerun()
                                st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            # 显示正常的按钮
                            if st.button("↩️ 移回待探索", key=f"done_btn_{i}_{item_name}", use_container_width=True, type="secondary"):
                                # 设置确认状态
                                st.session_state[confirm_key] = True
                                st.rerun()
                    
                    # 检查是否需要显示详情modal
                    if st.session_state.get(f"show_detail_modal_done_{i}_{item_name}", False):
                        with st.expander("📝 详情记录", expanded=True):
                            st.markdown(f"### {item_name}", unsafe_allow_html=True)
                            
                            # 获取当前的详情信息
                            current_time = filtered_done_df.iloc[i].get('时间', '')
                            current_location = filtered_done_df.iloc[i].get('地点', '')
                            current_process = filtered_done_df.iloc[i].get('过程记录', '')
                            
                            # 确保不是NaN
                            current_time = '' if pd.isna(current_time) else str(current_time)
                            current_location = '' if pd.isna(current_location) else str(current_location)
                            current_process = '' if pd.isna(current_process) else str(current_process)
                            
                            time_input = st.text_input("⏰ 时间", value=current_time, key=f"modal_time_done_{i}_{item_name}", placeholder="例如：2024-01-01 14:00")
                            location_input = st.text_input("📍 地点", value=current_location, key=f"modal_location_done_{i}_{item_name}", placeholder="例如：清华大学图书馆")
                            process_input = st.text_area("📖 过程记录", value=current_process, key=f"modal_process_done_{i}_{item_name}", placeholder="记录你的探索过程、感受和体验...", height=120)
                            
                            # 评分功能
                            st.markdown("---")
                            st.markdown("#### ⭐ 为此事项评分")
                            current_user_rating = get_user_rating(item_name, "done")
                            rating_options = ['', '1', '2', '3', '4', '5']
                            rating_labels = ['未评分', '1星', '2星', '3星', '4星', '5星']
                            rating_index = rating_options.index(current_user_rating) if current_user_rating in rating_options else 0
                            
                            user_rating = st.radio("选择评分", 
                                                 options=rating_options,
                                                 index=rating_index,
                                                 format_func=lambda x: rating_labels[rating_options.index(x)],
                                                 key=f"modal_rating_radio_done_{i}_{item_name}",
                                                 horizontal=True)
                            
                            col_save, col_close = st.columns(2)
                            with col_save:
                                if st.button("💾 保存详情", key=f"modal_save_details_done_{i}_{item_name}", use_container_width=True):
                                    save_task_details(item_name, time_input, location_input, process_input)
                                    if user_rating:  # 保存评分
                                        save_user_rating(item_name, user_rating, "done")
                                    st.success("详情信息已保存！")
                                    st.session_state[f"show_detail_modal_done_{i}_{item_name}"] = False
                                    st.rerun()
                            with col_close:
                                if st.button("❌ 关闭", key=f"modal_close_done_{i}_{item_name}", use_container_width=True):
                                    st.session_state[f"show_detail_modal_done_{i}_{item_name}"] = False
                                    st.rerun()
        else:
            if search_query_done.strip():
                st.markdown('<div class="empty-state">🔍 未找到匹配的事项</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="empty-state">🏆 暂无已完成的事件，加油完成一些吧！</div>', unsafe_allow_html=True)
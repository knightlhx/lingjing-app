import os
from flask import Flask, request, jsonify
import random
import json

app = Flask(__name__)

# ==========================================
# 1. 核心数据：完整 64 卦映射表
# Key 格式: "上卦_下卦" (例如: "兑_坎" 代表泽水困)
# ==========================================
HEXAGRAMS_DATA = {
    # --- 上卦: 乾 (天) ---
    "乾_乾": {"name": "乾", "summary": "天行健，君子以自强不息", "original": "元亨利贞。", "translation": "大吉大利，利于坚守正道。", "advice": "保持积极心态，行动果断，注意过刚易折。"},
    "乾_兑": {"name": "履", "summary": "履虎尾，小心翼翼", "original": "履虎尾，不咥人，亨。", "translation": "即使踩到老虎尾巴也不被咬，因为行为得体。", "advice": "循规蹈矩，礼貌待人，可化险为夷。"},
    "乾_离": {"name": "同人", "summary": "天火同人，志同道合", "original": "同人于野，亨。利涉大川，利君子贞。", "translation": "在野外与人同心，亨通，利于合作。", "advice": "打破门户之见，广泛结交朋友，合作共赢。"},
    "乾_震": {"name": "无妄", "summary": "天下雷行，真实无虚", "original": "元亨利贞。其匪正有眚，不利有攸往。", "translation": "顺其自然，不可妄为，守正则吉。", "advice": "诚实做人，不存侥幸，意外之财莫贪。"},
    "乾_巽": {"name": "小畜", "summary": "风行天上，小有积蓄", "original": "亨。密云不雨，自我西郊。", "translation": "力量尚弱，暂时受阻，但前景亨通。", "advice": "从小事做起，积累资源，不要急躁。"},
    "乾_坎": {"name": "讼", "summary": "天水违行，争讼之事", "original": "有孚窒惕，中吉，终凶。", "translation": "争执虽有理，但过程艰辛，结局往往不好。", "advice": "避免冲突，寻求调解，退一步海阔天空。"},
    "乾_艮": {"name": "否", "summary": "天地不交，闭塞不通", "original": "否之匪人，不利君子贞，大往小来。", "translation": "阴阳隔绝，小人得势，君子道消。", "advice": "低调隐忍，远离是非，等待时机转变。"},
    "乾_坤": {"name": "泰", "summary": "天地交泰，通达顺利", "original": "小往大来，吉亨。", "translation": "阴去阳来，局势向好，非常吉利。", "advice": "把握机遇，积极进取，目前运势极佳。"},

    # --- 上卦: 兑 (泽) ---
    "兑_乾": {"name": "夬", "summary": "泽上于天，决断清除", "original": "扬于王庭，孚号有厉。告自邑，不利即戎，利有攸往。", "translation": "公开宣布，警惕危险，和平解决优于战争。", "advice": "果断决策，清除障碍，但要注意方式方法。"},
    "兑_兑": {"name": "兑", "summary": "丽泽兑，喜悦沟通", "original": "亨，利贞。", "translation": "两泽相连，滋润万物，亨通利于正道。", "advice": "保持乐观，加强沟通，分享快乐。"},
    "兑_离": {"name": "革", "summary": "泽中有火，变革更新", "original": "巳日乃孚，元亨利贞，悔亡。", "translation": "到了合适时间才让人信服，变革大吉。", "advice": "顺应时代，大胆改革，去除旧弊。"},
    "兑_震": {"name": "随", "summary": "泽雷随，随时而动", "original": "元亨利贞，无咎。", "translation": "跟随潮流，随机应变，大吉。", "advice": "灵活变通，顺势而为，不要固执己见。"},
    "兑_巽": {"name": "归妹", "summary": "泽上有雷，少女出嫁", "original": "征凶，无攸利。", "translation": "强行前往有凶险，没有好处。", "advice": "认清形势，不要勉强结合，可能位置不当。"},
    "兑_坎": {"name": "困", "summary": "泽无水，困境受迫", "original": "亨，贞，大人吉，无咎。有言不信。", "translation": "资源枯竭，处境艰难，但守正可得亨通。", "advice": "沉默寡言，保存实力，等待转机。"},
    "兑_艮": {"name": "咸", "summary": "山上有泽，感应交融", "original": "亨，利贞。取女吉。", "translation": "男女相感，心意相通，娶妻吉利。", "advice": "真诚待人，情感交流，适合恋爱结婚。"},
    "兑_坤": {"name": "临", "summary": "泽上有地，居高临下", "original": "元亨利贞。至于八月有凶。", "translation": "阳气增长，局势看好，但盛极必衰。", "advice": "趁势而上，但要有危机意识，居安思危。"},

    # --- 上卦: 离 (火) ---
    "离_乾": {"name": "大有", "summary": "火天大有，丰盛所有", "original": "元亨。", "translation": "拥有万物，盛大丰有，大吉。", "advice": "戒骄戒躁，乐善好施，保持谦逊才能长久。"},
    "离_兑": {"name": "睽", "summary": "上火下泽，乖离对立", "original": "小事吉。", "translation": "背道而驰，小事可成，大事难合。", "advice": "求同存异，化解矛盾，从小事入手改善关系。"},
    "离_离": {"name": "离", "summary": "明两作，光明相继", "original": "利贞，亨。畜牝牛，吉。", "translation": "光明重叠，利于正道，像母牛一样温顺则吉。", "advice": "依附正道，保持热情，但要注意持久力。"},
    "离_震": {"name": "噬嗑", "summary": "雷电合而章，咬碎障碍", "original": "亨。利用狱。", "translation": "口中有物需咬断，利于执法决断。", "advice": "果断处理问题，排除干扰，依法办事。"},
    "离_巽": {"name": "旅", "summary": "山上有火，旅途漂泊", "original": "小亨，旅贞吉。", "translation": "小事亨通，旅途中守正则吉。", "advice": "谨慎交友，低调行事，适应陌生环境。"},
    "离_坎": {"name": "未济", "summary": "火水未济，尚未完成", "original": "亨。小狐汔济，濡其尾，无攸利。", "translation": "事情未完成，小狐狸差点过河湿了尾巴，无利。", "advice": "新的开始，充满希望，但要吸取教训，谨慎起步。"},
    "离_艮": {"name": "贲", "summary": "山下有火，文饰光彩", "original": "亨。小利有攸往。", "translation": "装饰美化，外表光鲜，小事有利。", "advice": "注重礼仪和形象，但不要过分追求虚荣。"},
    "离_坤": {"name": "晋", "summary": "明出地上，晋升前进", "original": "康侯用锡马蕃庶，昼日三接。", "translation": "受到赏赐，频繁接待，晋升迅速。", "advice": "抓住机会，表现优异，有望升职加薪。"},

    # --- 上卦: 震 (雷) ---
    "震_乾": {"name": "大壮", "summary": "雷在天上，声势浩大", "original": "利贞。", "translation": "阳气旺盛，力量强大，利于正道。", "advice": "自信有力，但不要鲁莽冲动，守正不移。"},
    "震_兑": {"name": "解", "summary": "雷雨作，困难解除", "original": "利西南。无所往，其来复吉。有攸往，夙吉。", "translation": "冰雪消融，困难解决，尽早行动则吉。", "advice": "放下包袱，轻装上阵，快速解决问题。"},
    "震_离": {"name": "丰", "summary": "雷电皆至，盛大丰满", "original": "亨，王假之，勿忧，宜日中。", "translation": "光明盛大，君王至此，不必担忧，如日中天。", "advice": "抓住高光时刻，但也需防备盛极而衰。"},
    "震_震": {"name": "震", "summary": "洊雷震，惊恐修省", "original": "亨。震来虩虩，笑言哑哑。", "translation": "雷声阵阵，起初恐惧，后来谈笑自若。", "advice": "经历惊吓后更加谨慎，化压力为动力。"},
    "震_巽": {"name": "恒", "summary": "雷风恒，持之以恒", "original": "亨，无咎，利贞。利有攸往。", "translation": "长久不变，坚持正道，利于行动。", "advice": "保持耐心，持之以恒，不要半途而废。"},
    "震_坎": {"name": "屯", "summary": "云雷屯，初难后成", "original": "元亨利贞，勿用有攸往，利建侯。", "translation": "万事开头难，需耐心经营，利于建立基础。", "advice": "不要急于求成，先打好根基，寻找合作伙伴。"},
    "震_艮": {"name": "颐", "summary": "山下有雷，颐养之道", "original": "贞吉。观颐，自求口实。", "translation": "观察养生之道，自己谋取食物。", "advice": "注意饮食健康，修身养性，谨言慎行。"},
    "震_坤": {"name": "复", "summary": "雷在地中，一阳来复", "original": "亨。出入无疾，朋来无咎。", "translation": "阳气回归，生机重现，吉利。", "advice": "重新开始，循序渐进，会有贵人相助。"},

    # --- 上卦: 巽 (风) ---
    "巽_乾": {"name": "小畜", "summary": "风行天上，小有积蓄", "original": "亨。密云不雨，自我西郊。", "translation": "力量尚弱，暂时受阻，但前景亨通。", "advice": "从小事做起，积累资源，不要急躁。"},
    "巽_兑": {"name": "中孚", "summary": "泽上有风，中心诚信", "original": "豚鱼吉，利涉大川，利贞。", "translation": "诚信感动猪鱼，大吉，利于冒险。", "advice": "以诚待人，信任为基础，可跨越障碍。"},
    "巽_离": {"name": "家人", "summary": "风自火出，家庭和睦", "original": "利女贞。", "translation": "各尽其责，女主内男主外，家庭吉利。", "advice": "重视家庭教育，分工明确，和谐共处。"},
    "巽_震": {"name": "益", "summary": "风雷激荡，增益进步", "original": "利有攸往，利涉大川。", "translation": "损上益下，获益良多，利于冒险。", "advice": "抓住机遇，大胆创新，会有意外收获。"},
    "巽_巽": {"name": "巽", "summary": "随风巽，谦逊进入", "original": "小亨，利有攸往，利见大人。", "translation": "和风相随，小事亨通，利于行动和见贵人。", "advice": "灵活渗透，委婉表达，借助外力达成目的。"},
    "巽_坎": {"name": "涣", "summary": "风行水上，涣散离散", "original": "亨。王假有庙，利涉大川，利贞。", "translation": "风吹水面波纹扩散，人心涣散，但可重整旗鼓。", "advice": "打破僵局，重新凝聚人心，化解矛盾。"},
    "巽_艮": {"name": "蛊", "summary": "山下有风，整治腐败", "original": "元亨，利涉大川。先甲三日，后甲三日。", "translation": "事物败坏需要整治，经过努力可获亨通。", "advice": "勇于改革，清理积弊，需要深思熟虑。"},
    "巽_坤": {"name": "升", "summary": "地中生木，上升成长", "original": "元亨，用见大人，勿恤，南征吉。", "translation": "树木生长，步步高升，不必忧虑，向南吉利。", "advice": "稳步上升，积累实力，前景一片大好。"},

    # --- 上卦: 坎 (水) ---
    "坎_乾": {"name": "需", "summary": "云上于天，等待时机", "original": "有孚，光亨，贞吉。利涉大川。", "translation": "诚信等待，光明亨通，利于克服艰难险阻。", "advice": "时机未到，耐心等待，做好准备工作。"},
    "坎_兑": {"name": "节", "summary": "泽上有水，节制适度", "original": "亨。苦节不可贞。", "translation": "水满则溢，需要节制，过度节俭则苦涩。", "advice": "制定规则，控制欲望，凡事要有度。"},
    "坎_离": {"name": "既济", "summary": "水火既济，大功告成", "original": "亨小，利贞。初吉终乱。", "translation": "事情已完成，小事亨通，开始吉利最后混乱。", "advice": "居安思危，防微杜渐，完美中孕育着危机。"},
    "坎_震": {"name": "解", "summary": "雷雨作，困难解除", "original": "利西南。无所往，其来复吉。有攸往，夙吉。", "translation": "冰雪消融，困难解决，尽早行动则吉。", "advice": "放下包袱，轻装上阵，快速解决问题。"},
    "坎_巽": {"name": "井", "summary": "木上有水，井养不穷", "original": "改邑不改井，无丧无得，往来井井。", "translation": "村落可变，水井不变，源源不断供养。", "advice": "坚守原则，挖掘内在潜力，服务大众。"},
    "坎_坎": {"name": "坎", "summary": "习坎，重重险阻", "original": "有孚维心，亨，行有尚。", "translation": "水流不断，内心诚信，虽险但可通。", "advice": "面对困难不退缩，保持信心，步步为营。"},
    "坎_艮": {"name": "蒙", "summary": "山下出泉，启蒙教育", "original": "亨。匪我求童蒙，童蒙求我。", "translation": "启发智慧，需要主动请教，不可强求。", "advice": "虚心学习，寻找良师益友，切忌自以为是。"},
    "坎_坤": {"name": "比", "summary": "地上有水，亲密辅助", "original": "吉。原筮，元永贞，无咎。", "translation": "团结互助，亲附贤能之人则吉祥。", "advice": "广结善缘，加入合适的团队或圈子。"},

    # --- 上卦: 艮 (山) ---
    "艮_乾": {"name": "遁", "summary": "天下有山，退避隐遁", "original": "亨，小利贞。", "translation": "及时退避，保全自身，小事有利。", "advice": "知难而退，暂避锋芒，等待最佳时机。"},
    "艮_兑": {"name": "损", "summary": "山下有泽，减损奉献", "original": "有孚，元吉，无咎，可贞。利有攸往。", "translation": "诚心减损欲望，大吉，无灾祸。", "advice": "舍小取大，投资未来，适度牺牲眼前利益。"},
    "艮_离": {"name": "贲", "summary": "山下有火，文饰光彩", "original": "亨。小利有攸往。", "translation": "装饰美化，外表光鲜，小事有利。", "advice": "注重礼仪和形象，但不要过分追求虚荣。"},
    "艮_震": {"name": "颐", "summary": "山下有雷，颐养之道", "original": "贞吉。观颐，自求口实。", "translation": "观察养生之道，自己谋取食物。", "advice": "注意饮食健康，修身养性，谨言慎行。"},
    "艮_巽": {"name": "蛊", "summary": "山下有风，整治腐败", "original": "元亨，利涉大川。先甲三日，后甲三日。", "translation": "事物败坏需要整治，经过努力可获亨通。", "advice": "勇于改革，清理积弊，需要深思熟虑。"},
    "艮_坎": {"name": "蒙", "summary": "山下出泉，启蒙教育", "original": "亨。匪我求童蒙，童蒙求我。", "translation": "启发智慧，需要主动请教，不可强求。", "advice": "虚心学习，寻找良师益友，切忌自以为是。"},
    "艮_艮": {"name": "艮", "summary": "兼山艮，静止止步", "original": "艮其背，不获其身；行其庭，不见其人。无咎。", "translation": "关注背部而非全身，行走在庭院却看不见人，无灾祸。", "advice": "适可而止，专注当下，不被外界干扰。"},
    "艮_坤": {"name": "谦", "summary": "地山谦，谦虚受益", "original": "亨，君子有终。", "translation": "高山藏于地下，谦虚之道，始终吉利。", "advice": "保持谦卑，不炫耀，是成功的关键。"},

    # --- 上卦: 坤 (地) ---
    "坤_乾": {"name": "泰", "summary": "天地交泰，通达顺利", "original": "小往大来，吉亨。", "translation": "阴去阳来，局势向好，非常吉利。", "advice": "把握机遇，积极进取，目前运势极佳。"},
    "坤_兑": {"name": "临", "summary": "泽上有地，居高临下", "original": "元亨利贞。至于八月有凶。", "translation": "阳气增长，局势看好，但盛极必衰。", "advice": "趁势而上，但要有危机意识，居安思危。"},
    "坤_离": {"name": "晋", "summary": "明出地上，晋升前进", "original": "康侯用锡马蕃庶，昼日三接。", "translation": "受到赏赐，频繁接待，晋升迅速。", "advice": "抓住机会，表现优异，有望升职加薪。"},
    "坤_震": {"name": "复", "summary": "雷在地中，一阳来复", "original": "亨。出入无疾，朋来无咎。", "translation": "阳气回归，生机重现，吉利。", "advice": "重新开始，循序渐进，会有贵人相助。"},
    "坤_巽": {"name": "升", "summary": "地中生木，上升成长", "original": "元亨，用见大人，勿恤，南征吉。", "translation": "树木生长，步步高升，不必忧虑，向南吉利。", "advice": "稳步上升，积累实力，前景一片大好。"},
    "坤_坎": {"name": "比", "summary": "地上有水，亲密辅助", "original": "吉。原筮，元永贞，无咎。", "translation": "团结互助，亲附贤能之人则吉祥。", "advice": "广结善缘，加入合适的团队或圈子。"},
    "坤_艮": {"name": "谦", "summary": "地山谦，谦虚受益", "original": "亨，君子有终。", "translation": "高山藏于地下，谦虚之道，始终吉利。", "advice": "保持谦卑，不炫耀，是成功的关键。"},
    "坤_坤": {"name": "坤", "summary": "地势坤，君子以厚德载物", "original": "元亨，利牝马之贞。", "translation": "柔顺包容，利于像母马一样坚韧地跟随正道。", "advice": "宜静不宜动，多听取他人意见，积累实力。"}
}

# ==========================================
# 2. 辅助函数：将爻值转换为卦名
# ==========================================

# 定义八卦的二进制表示 (从下到上: 初爻, 二爻, 三爻)
# 1 = 阳, 0 = 阴
TRIGRAM_BINARY_MAP = {
    (1, 1, 1): "乾", # 天
    (1, 1, 0): "兑", # 泽 (上缺)
    (1, 0, 1): "离", # 火 (中虚)
    (1, 0, 0): "震", # 雷 (仰盂 - 底实上虚? 易经通常震为长男，一阳在下) -> 修正：震是 [1, 0, 0] 吗？
                     # 标准先天八卦数对应二进制：
                     # 乾=111, 兑=110, 离=101, 震=100 (错，震是雷，一阳在下，应该是 100? 
                     # 让我们用更稳妥的方法：直接根据上下爻组合判断)
    
    # 重新校准标准二进制映射 (从下往上读):
    # 乾: 111
    # 兑: 110 (上爻阴)
    # 离: 101 (中爻阴)
    # 震: 100 (下爻阳，二三阴) -> 等等，震卦是“仰盂”，下面是一根阳爻，上面两根阴爻。所以是 100。
    # 巽: 011 (下爻阴，二三阳) -> 巽卦是“下断”，下面一根阴爻，上面两根阳爻。所以是 011。
    # 坎: 010 (中爻阳，一二阴) -> 坎卦是“中满”，中间一根阳爻，上下阴爻。所以是 010。
    # 艮: 001 (上爻阳，一二阴) -> 艮卦是“覆碗”，上面一根阳爻，下面两根阴爻。所以是 001。
    # 坤: 000
    
    (1, 1, 1): "乾",
    (1, 1, 0): "兑",
    (1, 0, 1): "离",
    (1, 0, 0): "震",
    (0, 1, 1): "巽",
    (0, 1, 0): "坎",
    (0, 0, 1): "艮",
    (0, 0, 0): "坤"
}

def get_trigram_name(yao_values):
    """
    yao_values: list of ints [v1, v2, v3], where v1 is bottom (initial), v3 is top.
    Returns string name like "乾".
    """
    if len(yao_values) != 3:
        return None
    
    # Convert to tuple for dict lookup
    key = tuple(yao_values)
    return TRIGRAM_BINARY_MAP.get(key, "未知")

def calculate_hexagram(yao_values):
    """
    Input: List of 6 integers (0 or 1), from bottom (index 0) to top (index 5).
    Output: Dict with original and changed hexagram info.
    """
    if len(yao_values) != 6:
        raise ValueError("Must provide exactly 6 yao values")

    # Split into lower (first 3) and upper (last 3)
    lower_yaos = yao_values[0:3]
    upper_yaos = yao_values[3:6]

    lower_name = get_trigram_name(lower_yaos)
    upper_name = get_trigram_name(upper_yaos)

    if not lower_name or not upper_name:
        raise ValueError("Invalid trigram combination")

    # Construct Key: Upper_Lower
    hex_key = f"{upper_name}_{lower_name}"
    
    original_data = HEXAGRAMS_DATA.get(hex_key)
    
    if not original_data:
        # Fallback for debugging
        return {
            "status": "error",
            "message": f"Hexagram key '{hex_key}' not found in database."
        }

    # Check for changing lines (values that are 6 or 9 usually indicate change in traditional divination, 
    # but here we assume user sends raw binary 0/1. 
    # To support "Changed Hexagram", we need to know WHICH lines are moving.
    # In this simplified API, let's assume if the input contains 'special' markers or we just calculate static.
    # For now, we return static result. If you want dynamic changes, the frontend needs to send which lines are moving.
    # Let's implement a simple logic: If any line is marked as 'moving' in a separate field, we flip it.
    
    # Assuming standard behavior: No automatic change unless specified. 
    # We will return the original. The frontend can handle "changed" by re-calling with flipped bits if needed.
    
    return {
        "status": "success",
        "data": {
            "original": original_data,
            "yao_details": yao_values, # Return back the values so frontend can draw them
            "has_change": False,       # Simplified for now
            "changed": None
        }
    }

# ==========================================
# 3. API Routes
# ==========================================

@app.route('/')
def index():
    return app.send_static_file('index.html')

@app.route('/api/calculate_yao', methods=['GET'])
def calculate_yao():
    """Simulate tossing coins to get one line value."""
    # 6, 7, 8, 9 are traditional numbers. 
    # 7 = Young Yang (Static)
    # 8 = Young Yin (Static)
    # 9 = Old Yang (Changing)
    # 6 = Old Yin (Changing)
    # For simplicity in this demo, we just return 0 or 1 randomly.
    # If you want true I-Ching probability, use weighted random.
    val = random.choice([0, 1])
    return jsonify({
        "status": "success",
        "data": {
            "value": val
        }
    })

@app.route('/api/get_hexagram_info', methods=['POST'])
def get_hexagram_info():
    """Receive 6 yao values and return full interpretation."""
    data = request.json
    yao_values = data.get('yao_values', [])
    
    try:
        result = calculate_hexagram(yao_values)
        return jsonify(result)
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)

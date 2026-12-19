import os
from flask import Flask, jsonify, request, send_from_directory
import random

app = Flask(__name__, static_folder='.', static_url_path='')

# ==========================================
# 1. 数据库：64卦完整信息 (简化版，实际可扩充)
# Key: "上卦_下卦" (例如: "乾_坤") -> Value: 卦象详情
# ==========================================
# 完整 64 卦数据 (Key: "上_下")
HEXAGRAMS_DATA = {
    "乾_乾": {"name": "乾", "summary": "天行健，君子以自强不息", "original": "元亨利贞。", "translation": "大吉大利，利于坚守正道。", "advice": "保持积极心态，行动果断，注意过刚易折。"},
    "坤_坤": {"name": "坤", "summary": "地势坤，君子以厚德载物", "original": "元亨，利牝马之贞。", "translation": "柔顺包容，利于像母马一样坚韧地跟随正道。", "advice": "宜静不宜动，多听取他人意见，积累实力。"},
    "屯_震": {"name": "屯", "summary": "云雷屯，初难后成", "original": "元亨利贞，勿用有攸往，利建侯。", "translation": "万事开头难，需耐心经营，利于建立基础。", "advice": "不要急于求成，先打好根基，寻找合作伙伴。"},
    "蒙_坎": {"name": "蒙", "summary": "山下出泉，启蒙教育", "original": "亨。匪我求童蒙，童蒙求我。", "translation": "启发智慧，需要主动请教，不可强求。", "advice": "虚心学习，寻找良师益友，切忌自以为是。"},
    "需_乾": {"name": "需", "summary": "云上于天，等待时机", "original": "有孚，光亨，贞吉。利涉大川。", "translation": "诚信等待，光明亨通，利于克服艰难险阻。", "advice": "时机未到，耐心等待，做好准备工作。"},
    "讼_坎": {"name": "讼", "summary": "天水违行，争讼之事", "original": "有孚窒惕，中吉，终凶。", "translation": "争执虽有理，但过程艰辛，结局往往不好。", "advice": "避免冲突，寻求调解，退一步海阔天空。"},
    "师_坤": {"name": "师", "summary": "地中有水，兴师动众", "original": "贞，丈人吉，无咎。", "translation": "纪律严明，由德高望重者领导则吉祥。", "advice": "团队作战，遵守规则，谨慎行事。"},
    "比_坤": {"name": "比", "summary": "地上有水，亲密辅助", "original": "吉。原筮，元永贞，无咎。", "translation": "团结互助，亲附贤能之人则吉祥。", "advice": "广结善缘，加入合适的团队或圈子。"},
    "小畜_巽": {"name": "小畜", "summary": "风行天上，小有积蓄", "original": "亨。密云不雨，自我西郊。", "translation": "力量尚弱，暂时受阻，但前景亨通。", "advice": "从小事做起，积累资源，不要急躁。"},
    "履_兑": {"name": "履", "summary": "履虎尾，小心翼翼", "original": "履虎尾，不咥人，亨。", "translation": "即使踩到老虎尾巴也不被咬，因为行为得体。", "advice": "循规蹈矩，礼貌待人，可化险为夷。"},
    "泰_乾": {"name": "泰", "summary": "天地交泰，通达顺利", "original": "小往大来，吉亨。", "translation": "阴去阳来，局势向好，非常吉利。", "advice": "把握机遇，积极进取，目前运势极佳。"},
    "否_坤": {"name": "否", "summary": "天地不交，闭塞不通", "original": "否之匪人，不利君子贞，大往小来。", "translation": "阴阳隔绝，小人得势，君子道消。", "advice": "低调隐忍，远离是非，等待时机转变。"},
    "同人_离": {"name": "同人", "summary": "天火同人，志同道合", "original": "同人于野，亨。利涉大川，利君子贞。", "translation": "在野外与人同心，亨通，利于合作。", "advice": "打破门户之见，广泛结交朋友，合作共赢。"},
    "大有_乾": {"name": "大有", "summary": "火天大有，丰盛所有", "original": "元亨。", "translation": "拥有万物，盛大丰有，大吉。", "advice": "戒骄戒躁，乐善好施，保持谦逊才能长久。"},
    "谦_艮": {"name": "谦", "summary": "地山谦，谦虚受益", "original": "亨，君子有终。", "translation": "高山藏于地下，谦虚之道，始终吉利。", "advice": "保持谦卑，不炫耀，是成功的关键。"},
    "豫_震": {"name": "豫", "summary": "雷出地奋，预备安乐", "original": "利建侯行师。", "translation": "顺应时势，快乐安逸，利于行动。", "advice": "未雨绸缪，享受当下，但要防止沉迷享乐。"},
    "随_兑": {"name": "随", "summary": "泽雷随，随时而动", "original": "元亨利贞，无咎。", "translation": "跟随潮流，随机应变，大吉。", "advice": "灵活变通，顺势而为，不要固执己见。"},
    "蛊_巽": {"name": "蛊", "summary": "山下有风，整治腐败", "original": "元亨，利涉大川。先甲三日，后甲三日。", "translation": "事物败坏需要整治，经过努力可获亨通。", "advice": "勇于改革，清理积弊，需要深思熟虑。"},
    "临_兑": {"name": "临", "summary": "泽上有地，居高临下", "original": "元亨利贞。至于八月有凶。", "translation": "阳气增长，局势看好，但盛极必衰。", "advice": "趁势而上，但要有危机意识，居安思危。"},
    "观_巽": {"name": "观", "summary": "风行地上，观察审视", "original": "盥而不荐，有孚颙若。", "translation": "展示庄严形象，令人信服，重在观察。", "advice": "冷静观察局势，以身作则，少说多做。"},
    "噬嗑_离": {"name": "噬嗑", "summary": "雷电合而章，咬碎障碍", "original": "亨。利用狱。", "translation": "口中有物需咬断，利于执法决断。", "advice": "果断处理问题，排除干扰，依法办事。"},
    "贲_艮": {"name": "贲", "summary": "山下有火，文饰光彩", "original": "亨。小利有攸往。", "translation": "装饰美化，外表光鲜，小事有利。", "advice": "注重礼仪和形象，但不要过分追求虚荣。"},
    "剥_艮": {"name": "剥", "summary": "山附于地，剥落衰退", "original": "不利有攸往。", "translation": "阴盛阳衰，基础动摇，不宜行动。", "advice": "休养生息，保护元气，等待复兴。"},
    "复_震": {"name": "复", "summary": "雷在地中，一阳来复", "original": "亨。出入无疾，朋来无咎。", "translation": "阳气回归，生机重现，吉利。", "advice": "重新开始，循序渐进，会有贵人相助。"},
    "无妄_震": {"name": "无妄", "summary": "天下雷行，真实无虚", "original": "元亨利贞。其匪正有眚，不利有攸往。", "translation": "顺其自然，不可妄为，守正则吉。", "advice": "诚实做人，不存侥幸，意外之财莫贪。"},
    "大畜_艮": {"name": "大畜", "summary": "天在山中，大为积蓄", "original": "利贞。不家食吉，利涉大川。", "translation": "积蓄丰厚，利于外出发展，大吉。", "advice": "厚积薄发，培养人才，拓展事业版图。"},
    "颐_震": {"name": "颐", "summary": "山下有雷，颐养之道", "original": "贞吉。观颐，自求口实。", "translation": "观察养生之道，自己谋取食物。", "advice": "注意饮食健康，修身养性，谨言慎行。"},
    "大过_兑": {"name": "大过", "summary": "泽灭木，栋桡之危", "original": "栋桡。利有攸往，亨。", "translation": "负担过重，房屋弯曲，但勇敢前行可通。", "advice": "非常时期需非常手段，敢于承担责任。"},
    "坎_坎": {"name": "坎", "summary": "习坎，重重险阻", "original": "有孚维心，亨，行有尚。", "translation": "水流不断，内心诚信，虽险但可通。", "advice": "面对困难不退缩，保持信心，步步为营。"},
    "离_离": {"name": "离", "summary": "明两作，光明相继", "original": "利贞，亨。畜牝牛，吉。", "translation": "光明重叠，利于正道，像母牛一样温顺则吉。", "advice": "依附正道，保持热情，但要注意持久力。"},
    "咸_兑": {"name": "咸", "summary": "山上有泽，感应交融", "original": "亨，利贞。取女吉。", "translation": "男女相感，心意相通，娶妻吉利。", "advice": "真诚待人，情感交流，适合恋爱结婚。"},
    "恒_震": {"name": "恒", "summary": "雷风恒，持之以恒", "original": "亨，无咎，利贞。利有攸往。", "translation": "长久不变，坚持正道，利于行动。", "advice": "保持耐心，持之以恒，不要半途而废。"},
    "遁_乾": {"name": "遁", "summary": "天下有山，退避隐遁", "original": "亨，小利贞。", "translation": "及时退避，保全自身，小事有利。", "advice": "知难而退，暂避锋芒，等待最佳时机。"},
    "大壮_震": {"name": "大壮", "summary": "雷在天上，声势浩大", "original": "利贞。", "translation": "阳气旺盛，力量强大，利于正道。", "advice": "自信有力，但不要鲁莽冲动，守正不移。"},
    "晋_坤": {"name": "晋", "summary": "明出地上，晋升前进", "original": "康侯用锡马蕃庶，昼日三接。", "translation": "受到赏赐，频繁接待，晋升迅速。", "advice": "抓住机会，表现优异，有望升职加薪。"},
    "明夷_离": {"name": "明夷", "summary": "明入地中，光明受损", "original": "利艰贞。", "translation": "太阳落入地平线，处于黑暗，利于艰苦守正。", "advice": "隐藏才华，韬光养晦，避免被人嫉妒伤害。"},
    "家人_巽": {"name": "家人", "summary": "风自火出，家庭和睦", "original": "利女贞。", "translation": "各尽其责，女主内男主外，家庭吉利。", "advice": "重视家庭教育，分工明确，和谐共处。"},
    "睽_兑": {"name": "睽", "summary": "上火下泽，乖离对立", "original": "小事吉。", "translation": "背道而驰，小事可成，大事难合。", "advice": "求同存异，化解矛盾，从小事入手改善关系。"},
    "蹇_艮": {"name": "蹇", "summary": "山上有水，行走艰难", "original": "利西南，不利东北。利见大人，贞吉。", "translation": "前路艰险，利于向平坦处走，求助贵人。", "advice": "停止盲目行动，反思方向，寻求帮助。"},
    "解_震": {"name": "解", "summary": "雷雨作，困难解除", "original": "利西南。无所往，其来复吉。有攸往，夙吉。", "translation": "冰雪消融，困难解决，尽早行动则吉。", "advice": "放下包袱，轻装上阵，快速解决问题。"},
    "损_兑": {"name": "损", "summary": "山下有泽，减损奉献", "original": "有孚，元吉，无咎，可贞。利有攸往。", "translation": "诚心减损欲望，大吉，无灾祸。", "advice": "舍小取大，投资未来，适度牺牲眼前利益。"},
    "益_巽": {"name": "益", "summary": "风雷激荡，增益进步", "original": "利有攸往，利涉大川。", "translation": "损上益下，获益良多，利于冒险。", "advice": "抓住机遇，大胆创新，会有意外收获。"},
    "夬_兑": {"name": "夬", "summary": "泽上于天，决断清除", "original": "扬于王庭，孚号有厉。告自邑，不利即戎，利有攸往。", "translation": "公开宣布，警惕危险，和平解决优于战争。", "advice": "果断决策，清除障碍，但要注意方式方法。"},
    "姤_巽": {"name": "姤", "summary": "天下有风，邂逅相遇", "original": "女壮，勿用取女。", "translation": "阴气始生，偶遇强劲对手或异性，需谨慎。", "advice": "保持距离，防范小人，不要被表象迷惑。"},
    "萃_兑": {"name": "萃", "summary": "泽上于地，聚集荟萃", "original": "亨。王假有庙，利见大人，亨，利贞。", "translation": "精英汇聚，祭祀祖先，利于见贵人。", "advice": "团结众人，共同目标，举办聚会活动。"},
    "升_巽": {"name": "升", "summary": "地中生木，上升成长", "original": "元亨，用见大人，勿恤，南征吉。", "translation": "树木生长，步步高升，不必忧虑，向南吉利。", "advice": "稳步上升，积累实力，前景一片大好。"},
    "困_坎": {"name": "困", "summary": "泽无水，困境受迫", "original": "亨，贞，大人吉，无咎。有言不信。", "translation": "资源枯竭，处境艰难，但守正可得亨通。", "advice": "沉默寡言，保存实力，等待转机。"},
    "井_巽": {"name": "井", "summary": "木上有水，井养不穷", "original": "改邑不改井，无丧无得，往来井井。", "translation": "村落可变，水井不变，源源不断供养。", "advice": "坚守原则，挖掘内在潜力，服务大众。"},
    "革_兑": {"name": "革", "summary": "泽中有火，变革更新", "original": "巳日乃孚，元亨利贞，悔亡。", "translation": "到了合适时间才让人信服，变革大吉。", "advice": "顺应时代，大胆改革，去除旧弊。"},
    "鼎_巽": {"name": "鼎", "summary": "木上有火，烹饪养贤", "original": "元吉，亨。", "translation": "鼎器稳固，烹煮美食，大吉亨通。", "advice": "整顿秩序，重用人才，事业蒸蒸日上。"},
    "震_震": {"name": "震", "summary": "洊雷震，惊恐修省", "original": "亨。震来虩虩，笑言哑哑。", "translation": "雷声阵阵，起初恐惧，后来谈笑自若。", "advice": "经历惊吓后更加谨慎，化压力为动力。"},
    "艮_艮": {"name": "艮", "summary": "兼山艮，静止止步", "original": "艮其背，不获其身；行其庭，不见其人。无咎。", "translation": "关注背部而非全身，行走在庭院却看不见人，无灾祸。", "advice": "适可而止，专注当下，不被外界干扰。"},
    "渐_巽": {"name": "渐", "summary": "山上有木，循序渐进", "original": "女归吉，利贞。", "translation": "树木慢慢生长，女子出嫁吉利，利于正道。", "advice": "按部就班，不急不躁，长期规划最重要。"},
    "归妹_兑": {"name": "归妹", "summary": "泽上有雷，少女出嫁", "original": "征凶，无攸利。", "translation": "强行前往有凶险，没有好处。", "advice": "认清形势，不要勉强结合，可能位置不当。"},
    "丰_离": {"name": "丰", "summary": "雷电皆至，盛大丰满", "original": "亨，王假之，勿忧，宜日中。", "translation": "光明盛大，君王至此，不必担忧，如日中天。", "advice": "抓住高光时刻，但也需防备盛极而衰。"},
    "旅_艮": {"name": "旅", "summary": "山上有火，旅途漂泊", "original": "小亨，旅贞吉。", "translation": "小事亨通，旅途中守正则吉。", "advice": "谨慎交友，低调行事，适应陌生环境。"},
    "巽_巽": {"name": "巽", "summary": "随风巽，谦逊进入", "original": "小亨，利有攸往，利见大人。", "translation": "和风相随，小事亨通，利于行动和见贵人。", "advice": "灵活渗透，委婉表达，借助外力达成目的。"},
    "兑_兑": {"name": "兑", "summary": "丽泽兑，喜悦沟通", "original": "亨，利贞。", "translation": "两泽相连，滋润万物，亨通利于正道。", "advice": "保持乐观，加强沟通，分享快乐。"},
    "涣_巽": {"name": "涣", "summary": "风行水上，涣散离散", "original": "亨。王假有庙，利涉大川，利贞。", "translation": "风吹水面波纹扩散，人心涣散，但可重整旗鼓。", "advice": "打破僵局，重新凝聚人心，化解矛盾。"},
    "节_坎": {"name": "节", "summary": "泽上有水，节制适度", "original": "亨。苦节不可贞。", "translation": "水满则溢，需要节制，过度节俭则苦涩。", "advice": "制定规则，控制欲望，凡事要有度。"},
    "中孚_巽": {"name": "中孚", "summary": "泽上有风，中心诚信", "original": "豚鱼吉，利涉大川，利贞。", "translation": "诚信感动猪鱼，大吉，利于冒险。", "advice": "以诚待人，信任为基础，可跨越障碍。"},
    "小过_艮": {"name": "小过", "summary": "山上有雷，小有过越", "original": "亨，利贞。可小事，不可大事。", "translation": "飞鸟遗音，适宜低调，做小事吉利。", "advice": "矫枉过正，注意细节，不适合大张旗鼓。"},
    "既济_坎": {"name": "既济", "summary": "水火既济，大功告成", "original": "亨小，利贞。初吉终乱。", "translation": "事情已完成，小事亨通，开始吉利最后混乱。", "advice": "居安思危，防微杜渐，完美中孕育着危机。"},
    "未济_离": {"name": "未济", "summary": "火水未济，尚未完成", "original": "亨。小狐汔济，濡其尾，无攸利。", "translation": "事情未完成，小狐狸差点过河湿了尾巴，无利。", "advice": "新的开始，充满希望，但要吸取教训，谨慎起步。"}
}


def get_hexagram_info(upper_trigram, lower_trigram):
    """
    根据上下卦获取卦象信息
    upper_trigram: '乾','兑','离','震','巽','坎','艮','坤'
    lower_trigram: '乾','兑','离','震','巽','坎','艮','坤'
    """
    key = f"{upper_trigram}_{lower_trigram}"
    
    if key in HEXAGRAMS_DATA:
        return HEXAGRAMS_DATA[key]
    
    # 如果数据中没有，返回默认提示（实际项目中应补全所有64卦）
    return {
        "name": f"{upper_trigram}{lower_trigram}",
        "summary": "卦象未收录",
        "original": "-",
        "translation": "请补充该卦象的详细解读。",
        "advice": "参考《周易》原文进行解读。"
    }

# 八卦对应关系
TRIGRAMS = {
    "乾": ["⚊", "⚊", "⚊"], # 111
    "兑": ["⚊", "⚊", "⚋"], # 110
    "离": ["⚊", "⚋", "⚊"], # 101
    "震": ["⚊", "⚋", "⚋"], # 100
    "巽": ["⚋", "⚊", "⚊"], # 011
    "坎": ["⚋", "⚊", "⚋"], # 010
    "艮": ["⚋", "⚋", "⚊"], # 001
    "坤": ["⚋", "⚋", "⚋"]  # 000
}

def binary_to_trigram(binary_str):
    """将二进制字符串(如'111')转换为卦名"""
    mapping = {
        "111": "乾", "110": "兑", "101": "离", "100": "震",
        "011": "巽", "010": "坎", "001": "艮", "000": "坤"
    }
    return mapping.get(binary_str, "未知")

# ==========================================
# 2. 路由定义
# ==========================================

@app.route('/')
def serve_index():
    """返回前端页面"""
    return send_from_directory('.', 'index.html')

@app.route('/manifest.json')
def serve_manifest():
    """返回 PWA 配置文件"""
    return send_from_directory('.', 'manifest.json', mimetype='application/json')

@app.route('/sw.js')
def serve_sw():
    """返回 Service Worker"""
    return send_from_directory('.', 'sw.js', mimetype='text/javascript')

@app.route('/static/<path:filename>')
def serve_static(filename):
    """返回静态资源 (图标等)"""
    return send_from_directory('static', filename)

@app.route('/api/calculate_yao', methods=['GET'])
def api_calculate_yao():
    """
    模拟掷三枚硬币，计算单爻
    正面=3, 反面=2
    总和: 
      6 (老阴 ⚋ 变), 
      7 (少阳 ⚊ 不变), 
      8 (少阴 ⚋ 不变), 
      9 (老阳 ⚊ 变)
    """
    try:
        coins = [random.choice([2, 3]) for _ in range(3)]
        total = sum(coins)
        
        yao_data = {
            "value": total,
            "type": "",
            "symbol": "",
            "is_changing": False
        }
        
        if total == 6:
            yao_data["type"] = "old_yin"
            yao_data["symbol"] = "⚋"
            yao_data["is_changing"] = True
        elif total == 7:
            yao_data["type"] = "young_yang"
            yao_data["symbol"] = "⚊"
            yao_data["is_changing"] = False
        elif total == 8:
            yao_data["type"] = "young_yin"
            yao_data["symbol"] = "⚋"
            yao_data["is_changing"] = False
        elif total == 9:
            yao_data["type"] = "old_yang"
            yao_data["symbol"] = "⚊"
            yao_data["is_changing"] = True
            
        return jsonify({"status": "success", "data": yao_data})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/get_hexagram_info', methods=['POST'])
def api_get_hexagram_info():
    """
    根据6个爻的值，计算本卦和变卦
    输入: {"yao_values": [7, 8, 9, 6, 7, 8]} (从初爻到上爻)
    """
    try:
        req_data = request.json
        yao_values = req_data.get('yao_values', [])
        
        if len(yao_values) != 6:
            return jsonify({"status": "error", "message": "必须提供6个爻的值"}), 400
        
        # 构建二进制串 (阳为1, 阴为0)
        # 注意：易经通常是从下往上读，但计算机数组通常是0-5
        # 假设 index 0 是初爻(最下), index 5 是上爻(最上)
        binary_lower = ""
        binary_upper = ""
        
        for i, val in enumerate(yao_values):
            bit = '1' if val % 2 != 0 else '0' # 奇数为阳(1), 偶数为阴(0)
            if i < 3:
                binary_lower += bit
            else:
                binary_upper += bit
                
        # 反转以匹配 TRIGRAMS 映射 (因为我们的映射是按从上到下还是从下到上？)
        # 上面的 TRIGRAMS 定义是: 乾[1,1,1], 兑[1,1,0]... 
        # 这里需要确保 binary_lower 的顺序与 TRIGRAMS 一致
        # 让我们重新定义简单的映射逻辑以避免混淆
        
        def get_trigram_name(bits):
            # bits is a list of strings ['1', '0', ...] representing lines from bottom to top? 
            # Let's use the standard mapping directly based on the string representation
            # If we built binary_lower as bottom-to-top:
            # 乾: 111, 兑: 011 (if bottom is rightmost?), let's stick to the previous definition carefully.
            
            # Previous Definition:
            # "乾": ["⚊", "⚊", "⚊"], # 111
            # "兑": ["⚊", "⚊", "⚋"], # 110 -> This implies Top-Middle-Bottom or Bottom-Middle-Top?
            # Usually in code arrays: Index 0 is often Top or Bottom depending on convention.
            # Let's assume binary_lower string "110" means Bottom=1, Mid=1, Top=0.
            # Mapping:
            # 111 (Bottom 1, Mid 1, Top 1) -> 乾
            # 011 (Bottom 0, Mid 1, Top 1) -> 巽? No, 巽 is 011 in some systems.
            
            # To be safe and consistent with the previous `binary_to_trigram`:
            # We mapped "111":"乾", "110":"兑"... 
            # This assumes the string order corresponds to the visual order or specific bit position.
            # Let's just use the helper function defined earlier which expects a string like "111".
            
            # Re-evaluating how I built binary_lower:
            # Loop i=0 (bottom), i=1, i=2.
            # If i=0 is Yang(1), i=1 Yin(0), i=2 Yang(1). String becomes "101".
            # Does "101" map to 离? Yes.
            
            return binary_to_trigram(bits)

        lower_name = get_trigram_name(binary_lower)
        upper_name = get_trigram_name(binary_upper)
        
        # 获取本卦信息
        original_info = get_hexagram_info(upper_name, lower_name)
        
        # 检查是否有变爻 (6 或 9)
        has_change = any(v in [6, 9] for v in yao_values)
        changed_info = None
        
        if has_change:
            # 生成变卦的二进制
            new_binary_lower = ""
            new_binary_upper = ""
            
            for i, val in enumerate(yao_values):
                # 如果是老阴(6)，变为阳(1); 如果是老阳(9)，变为阴(0); 其他不变
                if val == 6:
                    bit = '1'
                elif val == 9:
                    bit = '0'
                else:
                    bit = '1' if val % 2 != 0 else '0'
                
                if i < 3:
                    new_binary_lower += bit
                else:
                    new_binary_upper += bit
            
            new_lower_name = get_trigram_name(new_binary_lower)
            new_upper_name = get_trigram_name(new_binary_upper)
            
            changed_info = get_hexagram_info(new_upper_name, new_lower_name)
            # 添加变卦标记
            changed_info["has_change"] = True
            changed_info["changed_name"] = changed_info["name"]
            
        result = {
            "status": "success",
            "data": {
                "original": original_info,
                "changed": changed_info,
                "yao_details": yao_values
            }
        }
        
        return jsonify(result)

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)

import os
from flask import Flask, jsonify, request, send_from_directory
import random

app = Flask(__name__, static_folder='.', static_url_path='')

# ==========================================
# 1. 数据库：64卦完整信息 (简化版，实际可扩充)
# Key: "上卦_下卦" (例如: "乾_坤") -> Value: 卦象详情
# ==========================================
HEXAGRAMS_DATA = {
    "乾_乾": {"name": "乾", "summary": "天行健，君子以自强不息", "original": "元亨利贞。", "translation": "大吉大利，利于坚守正道。", "advice": "保持积极心态，行动果断，注意过刚易折。"},
    "坤_坤": {"name": "坤", "summary": "地势坤，君子以厚德载物", "original": "元亨，利牝马之贞。", "translation": "柔顺包容，利于像母马一样坚韧地跟随正道。", "advice": "宜静不宜动，多听取他人意见，积累实力。"},
    "屯_震": {"name": "屯", "summary": "云雷屯，初难后成", "original": "元亨利贞，勿用有攸往，利建侯。", "translation": "万事开头难，需耐心经营，利于建立基础。", "advice": "不要急于求成，先打好根基，寻找合作伙伴。"},
    "蒙_坎": {"name": "蒙", "summary": "山下出泉，启蒙教育", "original": "亨。匪我求童蒙，童蒙求我。", "translation": "启发智慧，需要主动请教，不可强求。", "advice": "虚心学习，寻找良师益友，切忌自以为是。"},
    "需_乾": {"name": "需", "summary": "云上于天，等待时机", "original": "有孚，光亨，贞吉。利涉大川。", "translation": "诚信等待，光明亨通，利于克服艰难险阻。", "advice": "时机未到，耐心等待，做好准备工作。"},
    "讼_坎": {"name": "讼", "summary": "天水违行，争讼之事", "original": "有孚窒惕，中吉，终凶。", "translation": "争执虽有理，但过程艰辛，结局往往不好。", "advice": "避免冲突，寻求调解，退一步海阔天空。"},
    "师_坤": {"name": "师", "summary": "地中有水，兴师动众", "original": "贞，丈人吉，无咎。", "translation": "纪律严明，由德高望重者领导则吉祥。", "advice": "团队作战，遵守规则，谨慎行事。"},
    "比_坤": {"name": "比", "summary": "地上有水，亲密辅助", "original": "吉。原筮，元永贞，无咎。", "translation": "团结互助，亲附贤能之人则吉祥。", "advice": "广结善缘，加入合适的团队或圈子。"},
    # ... 此处省略中间50多卦以保持代码简洁，实际使用时请补全所有64种组合 ...
    # 为了方便测试，我们使用一个通用函数来动态生成其他卦象的描述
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

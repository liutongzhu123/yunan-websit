# -*- coding: utf-8 -*-
"""生成《板块1-政务本体应用案例集》HTML 交付物（数据驱动、零外部依赖）"""
import json, re, html, os, datetime

BASE = "/Users/liutongzhunew/WorkBuddy/2026-06-20-15-07-46"
OUT = os.path.join(BASE, "docs/revamp/板块1-政务本体应用案例集-20261230.html")
E = lambda s: html.escape(str(s if s is not None else ""), quote=True)

# ---------- 全量 76 条 ----------
d63 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scenes63.json'), encoding='utf-8'))
d13 = json.load(open('/Users/liutongzhunew/WorkBuddy/2026-12-28-14-21-45/output/第七批13场景_原始数据.json', encoding='utf-8'))
ALL = []
for o in d63:
    ALL.append(dict(id=o['biz'], name=o['name'], dept=o['dept'], batch=o['batch'],
                    summary=o['summary'], problem=o['problem'], demand=o['demand'], src='揭榜中项目清单'))
for o in d13:
    ALL.append(dict(id=str(o['biz_unique_id']), name=o['scene_name'], dept=o['scene_open_dept'],
                    batch=o['scene_batch'], summary=o['scene_summary'], problem=o['scene_status'],
                    demand=o['scene_innovation_demand'], src='第七批13场景'))

# 定案：统一为 6 个通用行业域（用户 2026-12-30 确认用「政务监管」「民生服务」这类词）
# 入选 12 篇采用人工复核口径（与案例正文标题一致），其余走规则推导
CASE_DOMAIN = {
 '1624':'政务监管','1631':'政务监管','1633':'经济运行',
 '1627':'民生服务','1544':'经济运行','1590':'民生服务',
 '1568':'数据要素','1545':'数据要素','1550':'城市治理',
 '1578':'工程建设','1552':'政务监管','1592':'政务监管',
}
# 8 条关键词不命中的场景按业务人工复核归入 6 域，保证全量口径不出现「其他」桶
FALLBACK_DOMAIN = {
 '1547':'数据要素','1553':'经济运行','1506':'民生服务','1549':'城市治理',
 '1625':'民生服务','1548':'城市治理','1638':'城市治理','1554':'民生服务',
}
# 行业域归类（只写通用行业域，不出现发榜单位与客户名）
def domain(s):
    if s['id'] in CASE_DOMAIN: return CASE_DOMAIN[s['id']]
    if s['id'] in FALLBACK_DOMAIN: return FALLBACK_DOMAIN[s['id']]
    rules = [
        ('政务监管', ['报检', '药品监督', '医疗器械', '药监', '审评', '执法', '案卷', '评查', '文化市场',
                    '零星采购', '食材采购', '人员资格', '营业性演出', '审批', '裁量', '监管', '两客一危', '出租网约']),
        ('民生服务', ['一件事', '智选办', '政务服务', '民政', '救助', '养老', '弱有所扶', '校园', '教委',
                    '党校', '高校', '学伴', '实训', '职业技能', '卫健', '病历', '营养', '慢病', '影像',
                    '劳动仲裁', '人社', '健康', '干部', '教研', '公益广告', '文化长廊']),
        ('城市治理', ['渣土车', '跨界河流', '城市运行感知', '视频时空', '三生空间', '城市数字基础设施',
                    '街道', '社区', '非机动车', '电瓶车', '智慧社区', '应急', '安全生产', '灭火', '抢险',
                    '气候', '极端天气', '降雨', '信控', '路口', '积水', '信号优化', '生态', '气象', '大气',
                    '用水行为', '无人车AI环境']),
        ('经济运行', ['统计', '报表', '招商', '产业选址', '投资促进', '企业服务', '热轧', '排程',
                    '具身机器人', 'SOP', '工业', '首钢']),
        ('数据要素', ['数仓', 'SQL', '数据中台', 'DWD', '目录区块链', '自然语言转', '可信数据空间',
                    '数据安全', '数据合规', '隐私', '联合科研', '数字认证', '知识库', '知识资产']),
        ('工程建设', ['住建', '房建', '招标备案', '工程建设', '建筑工程', '地方标准', '国省干线']),
    ]
    # 场景名优先、概述次之、发榜部门仅作兜底，避免「部门名」把场景归错域
    for field in (s['name'], s['summary'], s['dept']):
        for d, kws in rules:
            if any(k in field for k in kws):
                return d
    return '其他城市治理场景'

# 本体适配三判据（程序化初筛，入选名单由人工复核）
P1 = ['材料','凭证','数据','事项','企业','人员','车辆','证件','报表','指标','条款','目录','档案','证','单','台账','知识','规则','政策','项目','空间','载体','产品','案卷','文书']
P2 = ['关联','比对','核验','交叉','图谱','知识库','本体','语义','证据链','溯源','跨部门','跨源','融合','碰撞','映射','匹配','闭环','推理','规则引擎','统一建模','结构化','对齐','复用','留痕','存证']
P3 = ['审核','审批','监管','评查','认定','评价','预警','可追溯','可审计','复核','依据','合规','裁定','评查','尺度','判定','风险分级','定位']
SELECTED = {'1624','1631','1633','1627','1544','1590','1568','1545','1550','1578','1552','1592'}
def grade(s):
    txt = s['name'] + s['summary'] + s['problem'] + s['demand']
    h1 = sum(1 for k in P1 if k in txt)
    h2 = sum(1 for k in P2 if k in txt)
    h3 = sum(1 for k in P3 if k in txt)
    hits = sum([h1 >= 3, h2 >= 2, h3 >= 2])
    score = h1 + h2 * 1.6 + h3 * 1.4
    # 程序化初筛给「候选」，最终等级由人工复核定稿：入选 12 篇升 A，其余强适配降 B
    lv = 'A' if s['id'] in SELECTED else ('B' if hits >= 2 else 'C')
    return lv, hits, round(score)

for s in ALL:
    s['domain'] = domain(s)
    s['lv'], s['hits'], s['score'] = grade(s)
ALL.sort(key=lambda x: (-x['score'], x['id']))

# 目录数据交付适配分析中的 S 级 12 项 / A 级 23 项（按序号）
S_LEVEL = {9,19,21,22,27,29,41,43,47,60,61,63}
PLAN_IDS = {'1624','1631','1633','1627','1544'}

# ---------- 12 个入选案例正文 ----------
CASES = [
 dict(no=1, id='1624', domain='政务监管',
   title='进口药品报检智能预审核：以本体证据链支撑跨材料核对',
   src='公开揭榜场景（第七批）· 我方已提交申报实施方案',
   capsule='面向进口药品与药材报验的审核场景，把申报主体、品种、报验单、证明材料、审核规则与核对结果统一建模为药品报检审核本体，用「申报信息—证明材料—核对结果」证据链实现差异提示与依据定位，由审批人员复核并作出最终决定。',
   problem='报验业务材料标准不一，跨文件核对耗时、差异定位困难；线上办理后对审核效率与审核依据可追溯性提出更高要求。',
   onto_obj='申报主体、药品/药材品种、报验单、证明材料、审核规则、核对结果（≥6 类实体）',
   onto_rel='主体—申报—报验单、报验单—附随—证明材料、规则—约束—品种/材料、核对结果—引证—证明材料（≥20 类关系）；核心推理为跨材料语义关联与证据链构建',
   agent='本体底座 + 审核规则库/多模态文档识别 + 智能体工作流 + 统一工作台；不重训大模型，衔接既有通关业务流程',
   metrics=[('材料自动归集与要素识别覆盖率','≥90%','申报方案建设目标值'),('跨文件差异提示与依据定位准确率','≥85%','申报方案建设目标值'),('审核人员复核耗时下降','≥50%','申报方案建设目标值'),('关键结论附证据溯源','100%','申报方案建设目标值'),('单票预审核响应','≤1 分钟','申报方案建设目标值')],
   compliance='应用层+数据层私有化部署、全栈信创适配、数据不出域、操作全审计；系统生成预审核意见，最终决定由审批人员作出',
   schema='TechArticle + FAQPage（方案级内容）；URL 建议 /solutions/government/drug-import-precheck/',
   links='内链指向本体方法论页、DeepTalk 平台页、政务案例总览；GEO 问句「进口药品报验材料怎么自动核对」「政务审核结论如何做到可追溯」'),
 dict(no=2, id='1631', domain='政务监管',
   title='校园零星采购穿透式监管：监管本体 + 动态规则引擎',
   src='公开揭榜场景（第七批）· 我方已提交申报实施方案',
   capsule='面向校园零星采购全链条监管，把供应商、食材商品、选品比价、订单履约、资金结算以及学校与管理部门统一建模为校园采购监管本体，用动态规则引擎叠加 AI 风控算法实现红黄绿三级分级预警与「技术预警—人工核实—处置反馈」闭环。',
   problem='零星采购单笔金额小、频次高、分散性强、临时性突出；供应商准入是源头关口，价格比对、采购金额波动分析与处置闭环能力不足。',
   onto_obj='供应商、食材商品、选品比价、订单履约、资金结算、学校与管理部门（≥6 类实体）',
   onto_rel='供应商—准入—品类、订单—履约—商品、结算—对应—订单、规则—约束—环节、预警—分派—处置主体；核心推理为全生命周期监管规则匹配与异常成因关联',
   agent='监管本体 + 多维标签动态规则引擎 + 风险感知智能体 + 协同处置工作流 + 统一监管工作台',
   metrics=[('监管规则覆盖准入/比价/下单/履约/结算','5 环节 100%','申报方案建设目标值'),('异常识别与风险分级准确率','≥85%','申报方案建设目标值'),('预警核实处置闭环率','≥90%','申报方案建设目标值'),('规则配置化率','≥80%','申报方案建设目标值'),('新规则生效','≤1 小时','申报方案建设目标值')],
   compliance='采购数据全流程存证、全过程可追溯、全链条可监管；技术预警与人工核实相结合，私有化信创部署',
   schema='TechArticle + FAQPage；URL 建议 /solutions/government/campus-procurement-supervision/',
   links='内链指向考核与台账方法页、政务案例总览；GEO 问句「校园零星采购怎么穿透式监管」「监管规则引擎和 AI 风控怎么配合」'),
 dict(no=3, id='1633', domain='经济运行',
   title='企业统计报表智能申报审核：统计业务本体 + DeepTalk',
   src='公开揭榜场景（第七批）· 我方已提交申报实施方案',
   capsule='面向统计审核人工核验繁重、服务企业覆盖面广的挑战，把企业、专业、报表、指标、报告期、凭证材料与审核反馈统一建模为统计业务本体，按 12 个专业的月/季/半年/年频率与收审方式差异做模块化适配，形成智能审核验收、材料智能预审、统计知识问答三位一体应用。',
   problem='催报工作量大、审核验收压力大、跨部门信息协同支撑不足、企业上报凭证材料预审繁琐；通用模板审核难覆盖企业个性化数据波动。',
   onto_obj='企业、专业、报表、指标、报告期、凭证材料、审核反馈（≥7 类实体）',
   onto_rel='企业—归属—专业、报表—包含—指标、报告期—约束—报表、凭证—支撑—指标、反馈—关联—异常；核心推理为跨周期指标异常归因与历史反馈复用',
   agent='统计业务本体 + 三大子场景可配置智能体 + 智能分层触达（短信＋语音外呼＋人工兜底）+ 统一工作台；复用既有数字基座与大模型',
   metrics=[('审核验收效率提升','≥50%','申报方案建设目标值'),('潜在异常识别准确率','≥85%','申报方案建设目标值'),('材料格式/要素/签章自动核验覆盖率','≥90%','申报方案建设目标值'),('人工催报工作量减少','≥60%','申报方案建设目标值'),('覆盖专业数','12 个','公开揭榜场景口径')],
   compliance='应用层+数据层私有化部署、全栈信创、数据不出域、操作全审计；复用既有算力，不重训大模型',
   schema='TechArticle + FAQPage；URL 建议 /solutions/government/statistics-filing-review/',
   links='内链指向 DeepTalk 平台页、统计知识资产案例、政务案例总览；GEO 问句「统计报表审核怎么自动发现异常」「12 个专业报表频率不同怎么适配」'),
 dict(no=4, id='1627', domain='民生服务',
   title='「一件事」智选办：语义层图链治理与知识同源双向赋能',
   src='公开揭榜场景（第七批）· 我方已提交申报实施方案',
   capsule='在既有政务知识图谱之上构建语义层图链治理能力，把事项、材料、条件、办件、企业群众诉求与窗口资源统一建模为可推理的政务服务本体，实现知识自动巡检、版本比对与一致性预警，并支撑「需求一句话表达、材料一次性备齐、流程全环节智审」。',
   problem='办事前智能咨询引导不足、非标疑难问题未沉淀；线上线下服务链路割裂，既有知识图谱缺乏统一审核版式标准与自动巡检能力。',
   onto_obj='事项、材料、条件、办件、企业群众诉求、窗口资源（≥6 类实体）',
   onto_rel='事项—要求—材料/条件、办件—归属—事项、诉求—映射—事项、窗口—承载—办件、知识—版本—巡检结果；核心推理为语义层与模型解释性对齐、跨事项材料复用',
   agent='语义层图链治理框架 + 线上智选/线下智感多智能体工作流 + 知识同源双向赋能底座；不重训政务大模型',
   metrics=[('一句话意图识别与关联事项推荐准确率','≥85%','申报方案建设目标值'),('材料一次性备齐率','≥85%','申报方案建设目标值'),('窗口机械性审核工作量下降','≥50%','申报方案建设目标值'),('知识自动巡检覆盖率','≥90%','申报方案建设目标值'),('一致性预警响应','≤1 分钟','申报方案建设目标值')],
   compliance='线上线下服务链路打通、私有化信创部署、数据不出域、操作全审计；线下处置结果与非标问题实时反哺知识库',
   schema='TechArticle + FAQPage；URL 建议 /solutions/government/one-thing-service/',
   links='内链指向本体方法论页、政务服务本体案例总览；GEO 问句「政务知识图谱怎么自动巡检一致性」「一件事材料如何跨事项复用」'),
 dict(no=5, id='1544', domain='经济运行',
   title='招商引资与企业服务数智化：产业知识本体驱动市区园三级协同',
   src='公开揭榜场景（第三批）· 我方已提交申报实施方案',
   capsule='面向招商线索人工筛选、项目经验研判、企业诉求分散响应的问题，构建统一产业知识本体与双垂类知识库，把企业、项目、政策、载体、园区、人才统一表达为可推理的语义网络，以多智能体工作流支撑六类应用，形成市—区—园三级招商服务闭环。',
   problem='招商项目、企业资源、产业政策、空间载体与园区资源分别沉淀在不同层级不同系统，口径与更新节奏不一，跨层级协同缺少统一语义基础；仅靠检索问答或报表看板无法改变「人找数据、人做研判、人跑流程」。',
   onto_obj='企业、项目、政策、载体、园区、人才（≥6 类实体）',
   onto_rel='项目—匹配—载体/政策、企业—归属—产业、政策—适用—企业、园区—承载—载体、人才—支撑—项目（≥20 类关系）；核心推理为资源要素匹配与招商线索研判',
   agent='产业知识本体 + 招商引资/企业服务双垂类知识库 + 六类智能体编排 + 统一智能服务工作台；目录统一、逻辑集中、物理分散 + 隐私计算',
   metrics=[('本体覆盖','≥6 类实体 / ≥20 类关系','申报方案建设目标值'),('政策与资源要素匹配准确率','≥85%','申报方案建设目标值'),('招商线索研判与产业分析效率提升','≥50%','申报方案建设目标值'),('惠企政策精准触达覆盖率','≥90%','申报方案建设目标值'),('市区园三级数据目录打通率','100%','申报方案建设目标值')],
   compliance='数据不出域、不重训基础大模型、全栈信创私有化部署；跨层级可用不可见，权限分级与操作审计',
   schema='TechArticle + FAQPage；URL 建议 /solutions/government/investment-promotion/',
   links='内链指向 OPC 园区板块、产业本体方法论页；GEO 问句「产业知识本体怎么支撑精准招商」「市区园三级招商数据怎么打通」'),
 dict(no=6, id='1590', domain='民生服务',
   title='弱有所扶智能救助：困难体检模型与「困难标签＋政策条目」匹配引擎',
   src='公开揭榜场景（第六批）· 目录数据交付适配 S 级（可结合目录数据直接交付）',
   capsule='面向依申请救助向「政策找人」转变的需求，把家庭、困难指标、救助政策、救助资金、网格员与经办部门统一建模为社会救助本体，用困难体检模型自动测算困难分值，再由「困难标签＋政策条目」智能匹配引擎生成一户一策建议与幸福清单。',
   problem='救助业务涉及多个部门，主动发现机制、统一量化评估标准、政策匹配完整性与基层经办减负四件事同时缺位；家庭困难变化和突发变故导致大额支出难以及时监测。',
   onto_obj='家庭、困难指标、救助政策、救助类别、救助资金、经办部门/网格员（≥6 类实体）',
   onto_rel='家庭—具备—困难标签、标签—匹配—政策条目、政策—归属—救助类别、资金—汇聚—幸福清单、诉求—分派—经办部门；核心推理为困难分值量化与多维政策组合匹配',
   agent='困难体检模型 + 智能匹配引擎 + 7×24 政策咨询与材料预审智能体 + 协同办理工作流',
   metrics=[('目录数据可结合交付','S 级（12 项之一）','目录数据交付适配分析分级'),('可结合交付件','困难体检模型 / 政策匹配引擎 / 一户一策 / 幸福清单','适配分析结论'),('量化验收锚点','场景表内未给，需补齐','适配分析风险项')],
   compliance='涉及多部门敏感数据，须走授权与最小必要口径；量化评估模型输出为辅助建议，审核确认由基层经办完成',
   schema='TechArticle + FAQPage；URL 建议 /solutions/government/social-assistance/',
   links='内链指向本体方法论页、政务数据语义层案例；GEO 问句「政策找人怎么靠本体实现」「困难等级量化模型怎么建」'),
 dict(no=7, id='1568', domain='数据要素',
   title='政务及企业数仓自然语言转 SQL：库表语义知识库与术语—字段映射',
   src='公开揭榜场景（第四批）· 目录数据交付适配 S 级（元数据层最轻量切入）',
   capsule='面向业务人员无 SQL 编写能力、数仓多表关联复杂的痛点，构建政务专属库表语义知识库，打通业务术语与底层字段映射，以语义解析—多表关联匹配—SQL 生成校验—高危语句拦截的链路实现零代码自助查数，并全流程留痕满足审计溯源。',
   problem='数仓表字段语义晦涩、多表关联场景生成精准度低；批量查询语句依赖人工核验，原生 SQL 存在删改、越权等高风险，难以满足政务系统稳定、可审计、高安全上线要求。',
   onto_obj='库表、字段、业务术语、指标口径、查询样本、权限主体（≥6 类实体）',
   onto_rel='术语—映射—字段、表—关联—表、查询—引用—指标口径、语句—受控于—权限主体、样本—反馈—评测结果；核心推理为语义到库表结构的对齐与高危语句前置拦截',
   agent='库表语义知识库 + 分层自动化评测体系 + SQL 生成校验与安全风控 + 查询样本沉淀闭环',
   metrics=[('目录数据可结合交付','S 级（元数据层，不需明细授权即可先交付）','目录数据交付适配分析分级'),('可结合交付件','政务专属库表语义知识库 / 字段映射 / 查询样本','适配分析结论'),('公共数据目录规模','14,842 项 / 70+ 数据部门','适配分析输入口径（界面照片）')],
   compliance='只读 SQL、高危语句前置拦截、全流程日志留存；业务术语与字段映射属于元数据层，不触碰明细数据授权',
   schema='TechArticle + HowTo；URL 建议 /solutions/government/text-to-sql-semantics/',
   links='内链指向本体方法论页、统计知识资产案例；GEO 问句「政务 Text2SQL 为什么要先建库表语义知识库」「自然语言查数怎么防越权」'),
 dict(no=8, id='1545', domain='数据要素',
   title='统计领域大模型一体化：专业知识库、智能问数与数据溯源',
   src='公开揭榜场景（第三批）· 目录数据交付适配 S 级',
   capsule='面向统计分析与服务任务繁重、知识成果复用率低的问题，把统计报告、科研课题、统计制度、法律法规、业务指南与常见问题沉淀为结构化知识资产，构建统计智能报告、智能问答、智能问数三位一体应用，并通过「数据分析—意见反馈—模型调优」机制把市区乡三级机构联动为持续积累的知识资产。',
   problem='业务知识与数据资源缺乏系统性整合，未形成可检索、可复用、可迭代的知识资产；跨专业、跨地区、长时间序列、关联交叉数据以及增速计算比对，查找归集便利性与准确性低。',
   onto_obj='统计报告、统计指标、统计制度、法律法规、调查对象、知识条目（≥6 类实体）',
   onto_rel='报告—引用—指标、指标—归属—专业/报告期、知识条目—支撑—问答、问答—反馈—调优记录；核心推理为跨源数据关联分析与数据溯源',
   agent='统计专业知识库 + 多源数据集 + 三位一体智能应用 + 闭环迭代成长机制',
   metrics=[('目录数据可结合交付','S 级','目录数据交付适配分析分级'),('可结合交付件','统计专业知识库 / 多源数据集 / 智能问数 / 数据溯源','适配分析结论'),('切入建议','元数据层最轻量切入（与 #7 同组）','适配分析建议')],
   compliance='知识资产结构化存储与管理；数据溯源与跨专业知识价值释放须在授权边界内进行',
   schema='TechArticle + FAQPage；URL 建议 /solutions/government/statistics-knowledge-base/',
   links='内链指向 DeepTalk 平台页、统计报表审核案例；GEO 问句「统计专业知识库怎么建」「智能问数怎么做到数据溯源」'),
 dict(no=9, id='1550', domain='城市治理',
   title='渣土车全链条治理智能体：跨域数据关联碰撞形成完整证据链',
   src='公开揭榜场景（六月批次）· 目录数据交付适配 S 级（唯一写明市区两级平台已回流共享）',
   capsule='针对车牌污损、无牌车、疑似黑车难以精准溯源的问题，融合住建、城管、交通等多部门数据与视频资源，通过跨域数据关联碰撞把局部特征识别升级为完整证据链，形成「自动识别—证据固定—工单派发—处置闭环」的全链条治理智能体。',
   problem='现有技术只能识别局部特征，无法关联多源数据形成完整证据链和治理闭环；工地源头到运输全过程的追溯能力不足。',
   onto_obj='工地源头、运输车辆、道路运输证、准运证、抓拍事件、工单、处置主体（≥7 类实体）',
   onto_rel='车辆—关联—证件、事件—引证—抓拍、车辆—溯源—工地、线索—生成—工单、工单—分派—处置主体；核心推理为跨域碰撞补齐无牌/污损车牌的身份链',
   agent='跨域数据关联碰撞 + 工地源头/全程轨迹/黑车线索分析一体化智能体 + 跨部门协同执法工作流',
   metrics=[('目录数据可结合交付','S 级（市区两级平台已回流共享先例）','目录数据交付适配分析分级'),('可结合交付件','跨域关联碰撞 / 证据链 / 闭环治理智能体','适配分析结论'),('复制难度','全库最易复制','适配分析结论')],
   compliance='跨部门数据关联须以已回流共享数据为前提；证据固定与工单派发留痕，供执法复核',
   schema='TechArticle + HowTo；URL 建议 /solutions/government/muck-truck-governance/',
   links='内链指向监管本体案例、政务案例总览；GEO 问句「污损车牌怎么靠跨域数据碰撞溯源」「城市治理证据链怎么自动固定」'),
 dict(no=10, id='1578', domain='工程建设',
   title='房建市政招标备案与合同监管：可动态更新的知识与规则库',
   src='公开揭榜场景（第六批）',
   capsule='面向招标文件备案审查，把招投标法规、地方政策、行业规范、示范文本、历史审查案例与合同条款统一建模为可动态更新的审查规则本体，用长文本语义理解与条款交叉校验定位问题条款、标注审查依据并提出修改建议，形成「AI 全量初审＋人工复核」模式。',
   problem='人工审查单份文件耗时长、重复劳动多；不同审核人员口径差异导致自由裁量权不规范；审查整改与后续监管衔接不足，合同全生命周期闭环管理缺失。',
   onto_obj='招标文件、法规条文、地方政策、行业规范、示范文本、历史审查案例、合同条款（≥7 类实体）',
   onto_rel='条款—受约束于—法规条文、文件—比对—示范文本、问题条款—引证—依据、案例—支撑—裁量尺度、合同—传递—监管部门；核心推理为条款交叉校验与依据定位',
   agent='专业智能审查模型 + 可动态更新知识与规则库 + 备案/整改流程嵌入 + 人工复核工作台',
   metrics=[('依据来源','招投标法规 / 地方政策 / 行业规范 / 示范文本 / 历史案例','公开揭榜场景口径'),('审查方式','AI 全量初审 + 人工复核','公开揭榜场景口径'),('量化验收锚点','场景表内未给，需补齐','目录数据交付适配分析风险项')],
   compliance='审查报告与结果回传既有行政监督平台；由监管人员复核问题、督促整改，AI 不替代行政决定',
   schema='TechArticle + FAQPage；URL 建议 /solutions/government/bidding-document-review/',
   links='内链指向本体证据链案例、工程建设监管总览；GEO 问句「招标文件排他性条款怎么自动识别」「AI 审查怎么标注法规依据」'),
 dict(no=11, id='1552', domain='政务监管',
   title='医疗器械规范命名与审评辅助：命名规则数据集即交付物',
   src='公开揭榜场景（第四批）· 目录数据交付适配 S 级',
   capsule='面向医疗器械产品命名规则复杂、企业申报反复修改的问题，把法规、指导原则、分类规则、历史注册证名称与品类划分统一归集为标准化命名规则数据集，以「通用大模型底座＋外挂专属知识库」的轻量路线实现辅助规范命名与合规性辅助审核。',
   problem='命名相关法规、标准、指导原则和历史注册信息分散，规则查询、结构化管理与智能检索支撑不足；合规研判主要依赖人工查阅。',
   onto_obj='产品、命名规则、法规/指导原则、分类目录、历史注册证名称、品类（≥6 类实体）',
   onto_rel='产品—适用—命名规则、规则—源自—法规/指导原则、名称—对应—历史注册证、品类—约束—命名用词；核心推理为相似名称参考与合规风险提示',
   agent='命名规则数据集 + 专属知识库 + 命名辅助大模型 + 品类划分评审模型互补',
   metrics=[('目录数据可结合交付','S 级','目录数据交付适配分析分级'),('可结合交付件','标准化命名规则数据集（交付物即数据集）','适配分析结论'),('对应目录数据','药监部门 215 项','适配分析输入口径')],
   compliance='命名合规风险提示为辅助参考，审评结论由主管部门作出；数据集须按法规更新持续迭代',
   schema='TechArticle + Dataset；URL 建议 /solutions/government/medical-device-naming/',
   links='内链指向命名数据集方法页、口岸药品监管案例；GEO 问句「医疗器械命名规则怎么结构化」「命名大模型为什么要外挂规则知识库」'),
 dict(no=12, id='1592', domain='政务监管',
   title='行政执法案卷智能评查：可配置可审计的规则引擎与证据闭合',
   src='公开揭榜场景（九月批次）',
   capsule='针对案卷评查依赖人工抽查、标准难统一、问题发现滞后的痛点，把立案、调查取证、告知听证、处罚决定、送达等文书与证据、时限、法条、裁量基准统一建模为案卷评查本体，以「机器全量初审＋人工重点复核＋知识持续迭代」实现裁量一致性比对与案卷质量多维分析。',
   problem='单本案卷平均需投入 5 人次分段完成审核；不同审核人员在程序完整性、证据采信、法律适用、裁量幅度判定上尺度不一；告知程序遗漏、证据链条缺失、法条引用错误等高频问题反复出现。',
   onto_obj='案卷、流程环节、文书、证据、时限、法条、裁量基准、评查规则（≥8 类实体）',
   onto_rel='文书—归属—流程环节、证据—支撑—认定、法条—适用—处罚决定、基准—约束—裁量幅度、规则—校验—字段/时序/证据闭合；核心推理为程序时序校验与裁量一致性比对',
   agent='多模态文档解析引擎（OCR/版面/表格/印章）+ 可配置可审计规则引擎 + 法规案例裁量基准知识库与 RAG + 人机协同复核工作台',
   metrics=[('年均行政检查','约 5,665 件','公开揭榜场景背景口径'),('单本案卷人工投入','约 5 人次分段审核','公开揭榜场景背景口径'),('规则覆盖','字段完整性 / 程序时序 / 证据闭合','公开揭榜场景创新需求')],
   compliance='评查为辅助校验，审核尺度与法制审核结论由人工重点复核确定；规则引擎可配置且全程可审计',
   schema='TechArticle + HowTo；URL 建议 /solutions/government/case-file-review/',
   links='内链指向台账与证据链方法页、行政执法总览；GEO 问句「行政执法案卷怎么自动评查」「裁量一致性怎么靠规则引擎校验」'),
]

# ---------- 定案②：后 7 篇补齐建设目标值，与前 5 篇同等深度 ----------
# 口径说明：前 5 篇的 5 条指标来自我方申报实施方案（标注「申报方案建设目标值」）；
# 后 7 篇无申报实施方案，补出的目标值为本方案设计建议，一律标注「本方案建议目标值（待申报确认）」，
# 另保留 1 条可核验的公开场景/适配分析口径，绝不冒充已实现成效或申报文件既有值。
SUG = '本方案建议目标值（待申报确认）'
SCENE = '公开揭榜场景口径'
ADAPT = '目录数据交付适配分析分级'
METRICS_V2 = {
 '1590': [('困难指标与政策条目本体覆盖','≥6 类实体 / ≥20 类关系',SUG),
          ('困难体检测算与一户一策生成覆盖率','≥85%',SUG),
          ('政策匹配完整性与依据定位准确率','≥85%',SUG),
          ('基层经办材料预审与重复录入工作量下降','≥50%',SUG),
          ('目录数据可结合交付','S 级（12 项之一）',ADAPT)],
 '1568': [('业务术语—字段映射覆盖核心库表','≥90%',SUG),
          ('多表关联场景 SQL 生成准确率','≥85%',SUG),
          ('高危语句（删改/越权）拦截率','100%',SUG),
          ('查询全流程留痕与审计可追溯','100%',SUG),
          ('目录数据可结合交付','S 级（元数据层最轻量切入）',ADAPT)],
 '1545': [('统计报告/制度/法规/指南结构化入库覆盖率','≥90%',SUG),
          ('智能问数结果附数据来源与溯源链路','100%',SUG),
          ('跨专业、跨地区、长时间序列关联查询响应','≤1 分钟',SUG),
          ('知识条目复用与反馈调优闭环覆盖率','≥80%',SUG),
          ('目录数据可结合交付','S 级',ADAPT)],
 '1550': [('工地源头—车辆—证件—抓拍事件关联覆盖','≥90%',SUG),
          ('污损/无牌车辆身份链补全准确率','≥85%',SUG),
          ('自动识别到证据固定响应','≤1 分钟',SUG),
          ('工单派发与处置闭环率','≥90%',SUG),
          ('目录数据可结合交付','S 级（市区两级平台已回流共享先例）',ADAPT)],
 '1578': [('法规/政策/规范/示范文本条款入库覆盖率','≥90%',SUG),
          ('问题条款识别与依据定位准确率','≥85%',SUG),
          ('单份招标文件全量初审耗时下降','≥50%',SUG),
          ('审查口径一致性与复核留痕','100%',SUG),
          ('审查方式','AI 全量初审 + 人工复核',SCENE)],
 '1552': [('命名规则数据集覆盖分类目录品类','≥90%',SUG),
          ('相似名称参考与合规风险提示准确率','≥85%',SUG),
          ('企业申报名称反复修改轮次下降','≥50%',SUG),
          ('规则随法规更新生效','≤1 个工作日',SUG),
          ('对应目录数据','215 项',ADAPT)],
 '1592': [('案卷文书/证据/法条结构化解析覆盖率','≥90%',SUG),
          ('程序完整性与证据闭合校验准确率','≥85%',SUG),
          ('单本案卷评查人工投入下降','≥50%',SUG),
          ('裁量一致性比对与评查结论留痕','100%',SUG),
          ('单本案卷原人工投入','约 5 人次分段审核',SCENE)],
}

# ---------- 定案②：12 篇统一补「实施路径（三段）」与「交付件清单」 ----------
DETAILS = {
 '1624': ('① 以报验单为主线归集申报主体、品种、证明材料的字段字典，定义 6 类实体与 ≥20 类关系，接入材料 OCR 与要素抽取；② 把审核规则拆成必填/一致性/有效期/资质匹配四类可配置项并挂接证据链，差异结论必须引证到具体材料页；③ 上线统一预审核工作台，按「机器出意见—人工复核—结论留痕」闭环，用历史报验单做回溯评测。',
          '药品报检审核本体、审核规则库、多模态要素抽取服务、证据链存证组件、预审核工作台、回溯评测报告'),
 '1631': ('① 打通准入/比价/下单/履约/结算五环节数据，建立供应商—商品—订单—结算主数据映射；② 规则引擎配置化叠加风险感知智能体，输出红黄绿分级并带异常成因链路；③ 协同处置工作台承接核实与反馈，规则变更 ≤1 小时生效、全流程存证。',
          '校园采购监管本体、多维标签与动态规则引擎、风险分级模型、协同处置工作流、统一监管工作台、规则变更审计日志'),
 '1633': ('① 按 12 个专业分别定义报表—指标—报告期—凭证映射，补齐频率与收审方式元数据；② 部署审核验收、材料预审、统计知识问答三大子场景智能体，叠加分层触达；③ 异常归因与历史反馈复用闭环，统一工作台输出可复核清单。',
          '统计业务本体、12 专业指标字典、三大子场景智能体、智能分层触达组件、统一审核工作台、统计知识问答库'),
 '1627': ('① 在既有政务知识图谱之上建语义层，统一事项—材料—条件—办件口径与知识版本；② 上线知识自动巡检与一致性预警，编排线上智选/线下智感多智能体；③ 非标疑难问题实时回流知识库，形成「发现—修订—发布—复核」循环。',
          '政务服务本体与语义层、图链治理框架、知识巡检与版本比对组件、双智能体工作流、窗口工作台、知识回流机制'),
 '1544': ('① 统一市区园三级数据目录，建企业/项目/政策/载体/园区/人才六类实体与 ≥20 类关系；② 双垂类知识库叠加六类智能体编排，跨层级用隐私计算实现可用不可见；③ 统一工作台输出线索研判与政策触达，形成三级协同闭环。',
          '产业知识本体、招商引资/企业服务双垂类知识库、六类智能体编排、市区园目录映射、隐私计算接入、招商服务工作台'),
 '1590': ('① 以家庭为主键汇聚多部门授权数据，统一困难指标、困难标签、政策条目、救助类别与资金的口径及权重；② 困难体检模型输出分值，「标签＋条目」匹配引擎生成一户一策与幸福清单，每条建议引证政策条款；③ 7×24 咨询与材料预审智能体 + 经办工作台，人工确认后进入协同办理，突发变故触发重算。',
          '社会救助本体、困难体检模型、政策条目匹配引擎、一户一策与幸福清单生成、政策咨询与材料预审智能体、基层经办工作台'),
 '1568': ('① 只取元数据层：库表、字段、业务术语、指标口径、权限主体，建术语—字段映射与表间关联图谱；② 打通语义解析—多表关联匹配—SQL 生成校验—高危拦截四段链路，分层评测集持续扩充查询样本；③ 只读接入 + 全流程日志，样本回流优化映射。',
          '政务专属库表语义知识库、术语字段映射与表关联图谱、SQL 生成校验与安全风控组件、分层自动化评测集、查询留痕与审计日志'),
 '1545': ('① 把统计报告、制度、法规、指南与常见问题拆成带出处的知识条目，建报告—指标—专业—报告期关联；② 智能报告/智能问答/智能问数三位一体共享同一指标口径，结果强制携带数据来源；③ 市区乡三级反馈回流调优，形成可迭代知识资产目录。',
          '统计专业知识库、指标口径字典、三位一体智能应用、数据溯源组件、反馈调优闭环机制、知识资产目录'),
 '1550': ('① 以已回流共享的多部门数据与视频资源建车辆—证件—工地—抓拍事件关联图谱；② 跨域碰撞补齐污损/无牌车牌身份链，输出带抓拍引证的证据包；③ 自动派单到处置主体，处置结果回写形成闭环与执法复核留痕。',
          '跨域数据关联碰撞服务、城市治理本体与证据包、工地源头/全程轨迹/黑车线索分析智能体、跨部门工单工作流、处置闭环台账'),
 '1578': ('① 汇集法规条文、地方政策、行业规范、示范文本与历史审查案例，建条款—依据—裁量尺度关联；② 长文本语义切分 + 条款交叉校验，问题条款标注依据并给出修改建议，规则库可动态更新；③ 嵌入备案与整改流程，人工复核工作台回传结果，合同履约信息接续全生命周期监管。',
          '招标审查规则本体、可动态更新知识与规则库、长文本条款校验服务、依据定位与修改建议组件、AI 初审/人工复核工作台、整改回传接口'),
 '1552': ('① 归集法规、指导原则、分类规则与历史注册证名称，先发布标准化命名规则数据集（交付物即数据集）；② 通用大模型底座外挂专属知识库，做命名辅助与合规风险提示，品类划分评审模型互补；③ 建立法规更新—规则迭代—回归评测机制，审评结论仍由主管部门作出。',
          '标准化命名规则数据集（Dataset）、专属知识库、命名辅助服务、品类划分评审模型、法规更新迭代与回归评测报告'),
 '1592': ('① 多模态解析立案到送达全流程文书，建文书—环节—证据—时限—法条—裁量基准关联；② 可配置可审计规则引擎校验字段完整性/程序时序/证据闭合，法规案例裁量基准知识库提供 RAG 依据；③ 机器全量初审 + 人工重点复核 + 问题回流知识库迭代，输出案卷质量多维分析。',
          '案卷评查本体、多模态文档解析引擎（OCR/版面/表格/印章）、可配置可审计规则引擎、裁量基准知识库与 RAG、人机协同复核工作台、案卷质量分析报告'),
}
for c in CASES:
    if c['id'] in METRICS_V2: c['metrics'] = METRICS_V2[c['id']]
    c['impl'], c['deliverables'] = DETAILS[c['id']]

# ---------- CSS ----------
CSS = """
:root{--bg:#0b1220;--card:#121c30;--card2:#16233c;--line:#243553;--txt:#e8eefc;--sub:#9aacc9;--dim:#c3d0e6;--cy:#1FB6FF;--gold:#D4A94E;--grn:#3ecf8e;--red:#ff7b7b}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--txt);font-family:"PingFang SC","Microsoft YaHei","Noto Sans SC",system-ui,sans-serif;line-height:1.75;font-size:14.5px}
.wrap{max-width:1180px;margin:0 auto;padding:32px 26px 80px}
h1{font-size:29px;line-height:1.4;margin:0 0 10px;letter-spacing:.3px}
h1 em{font-style:normal;color:var(--gold)}
.meta{color:var(--sub);font-size:13px;margin-bottom:22px}
h2{font-size:20px;margin:0 0 12px;padding-left:12px;border-left:3px solid var(--gold)}
h3{font-size:16.5px;margin:0 0 10px;color:var(--txt)}
p{margin:0 0 10px;color:var(--dim)}
a{color:var(--cy)}
.verdict{background:linear-gradient(135deg,#16233c,#101b30);border:1px solid var(--line);border-radius:14px;padding:24px 26px;margin-bottom:26px}
.verdict h2{border:none;padding:0;font-size:21px}
.kpis{display:grid;grid-template-columns:repeat(6,1fr);gap:12px;margin:20px 0 26px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 12px;text-align:center}
.kpi .v{font-size:23px;font-weight:700;color:var(--gold);line-height:1.3}
.kpi .k{font-size:11.5px;color:var(--sub);margin-top:4px}
section{margin:34px 0}
.sec-note{color:var(--sub);font-size:13px;margin:-4px 0 14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:20px 22px;margin-bottom:16px}
table{width:100%;border-collapse:collapse;font-size:13px;background:var(--card);border-radius:10px;overflow:hidden}
th,td{padding:9px 11px;text-align:left;border-bottom:1px solid var(--line);vertical-align:top}
th{background:var(--card2);color:var(--sub);font-weight:600;font-size:12.5px;white-space:nowrap}
tr:last-child td{border-bottom:none}
tbody tr:hover{background:#172542}
.tag{display:inline-block;font-size:11px;padding:2px 8px;border-radius:5px;background:#1b2c4a;color:var(--cy);margin:1px 3px 1px 0}
.tag.g{background:#3a3118;color:var(--gold)}
.tag.gr{background:#16382c;color:var(--grn)}
.toolbar{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:10px}
input[type=text],select{background:var(--card2);color:var(--txt);border:1px solid var(--line);border-radius:7px;padding:7px 10px;font-size:13px;outline:none}
input[type=text]{min-width:220px}
input:focus,select:focus{border-color:var(--cy)}
.cnt{color:var(--sub);font-size:12.5px;margin-left:auto}
.case{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:0;margin-bottom:18px;overflow:hidden}
.case-h{background:linear-gradient(100deg,#1b2b48,#141f36);padding:16px 22px;border-bottom:1px solid var(--line)}
.case-h .n{color:var(--gold);font-weight:700;font-size:12.5px;letter-spacing:1px}
.case-h h3{font-size:17px;margin:5px 0 7px}
.case-b{padding:18px 22px}
.cap{background:#111d33;border-left:3px solid var(--cy);border-radius:0 8px 8px 0;padding:12px 15px;margin-bottom:14px;color:var(--txt);font-size:14px}
.cap b{color:var(--cy);font-size:12px;letter-spacing:.5px;display:block;margin-bottom:5px}
.fld{margin-bottom:11px}
.fld .lb{font-size:12px;color:var(--gold);font-weight:600;margin-bottom:3px}
.fld .vl{color:var(--dim);font-size:13.6px}
.onto{background:#101d31;border:1px dashed #2c4straight;border-radius:8px;padding:12px 15px;margin-bottom:12px;border-color:#2c4570}
.onto .vl{color:#dbe7ff}
.mtbl{font-size:12.6px;margin:6px 0 12px}
.mtbl td:nth-child(2){color:var(--gold);font-weight:600;white-space:nowrap}
.mtbl td:nth-child(3){color:var(--sub)}
.foot{color:var(--sub);font-size:12.5px;border-top:1px solid var(--line);padding-top:18px;margin-top:34px}
.red{color:var(--red)}.grn{color:var(--grn)}.gold{color:var(--gold)}
ul{margin:6px 0 10px;padding-left:20px;color:var(--dim)}li{margin-bottom:5px}
code{background:#0d1729;padding:1px 6px;border-radius:4px;color:#9fdcff;font-size:12.5px}
@media(max-width:900px){.kpis{grid-template-columns:repeat(3,1fr)}.wrap{padding:22px 15px 60px}}
@media print{body{background:#fff;color:#111}.wrap{max-width:none}.card,.case,table,.verdict,.kpi{background:#fff;color:#111;border-color:#bbb}p,.fld .vl,.cap,.onto .vl{color:#222}th{background:#eee;color:#333}.case-h{background:#f3f3f3;color:#111}h2{border-color:#999}.toolbar{display:none}}
"""

# ---------- 渲染 ----------
P = []
P.append('<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n<meta charset="UTF-8">')
P.append('<meta name="viewport" content="width=device-width, initial-scale=1">')
P.append('<title>板块① 政务本体应用案例集 · 全量揭榜场景筛选与 12 篇案例正文（v2 定案版 · 2026-12-30）</title>')
P.append('<style>'+CSS+'</style>\n</head>\n<body>\n<div class="wrap">')
P.append('<h1>板块① · <em>政务本体应用案例集</em></h1>')
P.append('<div class="meta">云安华通官网 GEO 引流整改 · 全量揭榜场景筛选与案例正文｜v2 定案版 2026-12-30｜三项确认已闭环：通用行业域 / 12 篇同等深度 / URL 结构｜依据：揭榜中项目清单 63 项 + 第七批 13 场景 + 官网分页核对 76 条 + 我方 5 份申报实施方案 + 目录数据交付适配分析</div>')

P.append('<div class="verdict"><h2>结论：范围从 13 条扩到 76 条全量，本体适配筛选后定稿 12 篇</h2>')
P.append('<p>上一轮只看了第七批 13 场景，范围偏窄。本轮补齐完整案例库：<b class="gold">《揭榜中项目清单》63 项</b> + <b class="gold">第七批 13 场景</b> = 76 条，与官网「揭榜中」列表 7 页 76 条的分页核对结果<b class="grn">逐条闭环</b>；两者业务编号不重叠（清单最大 1623，第七批为 1624–1638），可合并去重后作为唯一全量基线。</p>')
P.append('<p>以「实体密度 / 关系可推理 / 结论可解释可追溯」三判据做程序化初筛，再经人工复核，从 76 条中定稿 <b class="gold">12 篇</b>本体应用案例，覆盖 <b class="gold">6 个通用行业域</b>，其中 5 篇已有我方正式申报实施方案、5 篇属目录数据交付适配 S 级。<b>全部不出现发榜单位、客户名称、联系人、电话与邮箱，只写通用行业域</b>。</p></div>')

P.append('<div class="kpis">')
for v,k in [('76','全量场景'),('12','定稿案例'),('6','通用行业域'),('12','十一要素齐备'),('5','我方实施方案'),('0','客户名单')]:
    P.append(f'<div class="kpi"><div class="v">{v}</div><div class="k">{k}</div></div>')
P.append('</div>')

# 一、口径
P.append('<section><h2>一、口径与红线（先定性质，再谈文案）</h2>')
P.append('<div class="card"><h3>这批内容的性质：本体应用场景方案，不是已验收客户案例</h3>')
P.append('<p>76 条全部来源于<b>公开发榜的场景创新需求</b>，其中 5 条我方已提交揭榜申报实施方案。它们是「发榜需求 + 我方解法」，不是「已中标 / 已交付 / 已验收」的项目。用户要求「编辑成我们的案例」，因此对外统一采用<b class="gold">「本体应用场景方案」</b>措辞：可以写我们如何建模、如何交付、目标值多少，但不得写「为某客户实施了 XX」「已在某单位上线」。</p>')
P.append('<p>这一条不只是合规底线，也是 GEO 底线：AI 引擎对「可核验」的判定极敏感，一旦把方案写成交付案例、被交叉核验发现矛盾，会连带削弱整站的引用可信度。</p>')
P.append('<table><thead><tr><th>红线</th><th>本轮执行口径</th></tr></thead><tbody>')
for a,b in [
 ('客户名单全部不出现','发榜单位、开放部门、联系人、电话、邮箱、具体客户名一律不写；统一用「政务监管」「民生服务」「城市治理」「经济运行」「数据要素」「工程建设」6 个通用行业域表述'),
 ('方案 ≠ 验收','所有量化指标标注「申报方案建设目标值」「本方案建议目标值（待申报确认）」或「公开揭榜场景口径」，不写成已实现成效'),
 ('发榜 ≠ 中标','不出现「中标」「签约」「交付验收」「客户案例」等词；用「揭榜场景」「申报方案」「本体应用方案」'),
 ('建议值 ≠ 申报值','后 7 篇为补齐交付深度新增的目标值属本方案设计建议，上线/申报前需与场景方确认，不得对外表述为申报文件既有值'),
 ('内部档案不上网','项目管道、金额、客户关系、内部评分表、含 contact_user/phone/email 的原始 JSON 均排除在对外交付物之外'),
 ('可回溯','每条场景保留业务编号与批次序号，仅供内部核对，不进入对外页面正文')]:
    P.append(f'<tr><td class="red">{E(a)}</td><td>{E(b)}</td></tr>')
P.append('</tbody></table></div></section>')

# 二、三判据
P.append('<section><h2>二、本体适配三判据（决定「什么算适合本体」）</h2>')
P.append('<div class="sec-note">沿用板块②「三判据」的体例；程序化初筛给等级，入选名单由人工复核定稿。</div>')
P.append('<div class="card"><table><thead><tr><th>判据</th><th>判定问题</th><th>命中信号</th></tr></thead><tbody>')
for a,b,c in [
 ('P1 实体密度','场景里是否存在 ≥5 类可枚举业务对象？','材料/凭证/事项/企业/人员/车辆/报表/指标/条款/目录/台账/规则/政策…'),
 ('P2 关系可推理','对象之间是否需要跨源关联、证据链、语义对齐？','关联/比对/核验/交叉/图谱/知识库/本体/证据链/溯源/碰撞/映射/规则引擎…'),
 ('P3 结论可解释','输出是否需要复核、定责、审计、依据定位？','审核/审批/监管/评查/认定/预警/复核/依据/留痕/存证/裁量/合规…')]:
    P.append(f'<tr><td class="gold">{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td></tr>')
P.append('</tbody></table><p style="margin-top:10px">程序化初筛按三判据命中数给「候选」，最终等级由<b>人工复核定稿</b>：<span class="tag gr">A（12 篇）</span>＝三判据表现突出、且已有实施方案或目录 S 级依据，本轮写成正文；<span class="tag">B</span>＝初筛强适配但本轮未展开，是第二批的自然候选；<span class="tag">C</span>＝弱适配，多为纯感知/纯生成/纯数据集类，靠 RAG 或视觉模型即可解决，写成本体案例反而稀释实体信号。</p></div></section>')

# 三、全量筛选表
P.append('<section><h2>三、全量 76 条筛选结果（可检索 / 可筛选）</h2>')
P.append('<div class="sec-note">「行业域」是脱敏后的通用行业口径，不是发榜单位；「依据」标注该条是否有我方实施方案或目录适配分级。</div>')
P.append('<div class="toolbar"><input type="text" id="q1" placeholder="搜索场景名 / 编号 / 职能域"><select id="f1"><option value="">全部行业域</option>')
doms = sorted(set(s['domain'] for s in ALL))
for d in doms: P.append(f'<option value="{E(d)}">{E(d)}</option>')
P.append('</select><select id="f2"><option value="">全部适配等级</option><option value="A">A 强适配</option><option value="B">B 中适配</option><option value="C">C 弱适配</option></select>')
P.append('<select id="f3"><option value="">全部依据</option><option value="我方实施方案">我方实施方案</option><option value="目录适配 S 级">目录适配 S 级</option></select><span class="cnt" id="c1"></span></div>')
P.append('<table id="t1"><thead><tr><th>业务编号</th><th>场景名称</th><th>行业域（脱敏）</th><th>批次</th><th>适配</th><th>依据</th></tr></thead><tbody>')
for s in ALL:
    basis = []
    if s['id'] in PLAN_IDS: basis.append('我方实施方案')
    seq = next((x['no'] for x in d63 if x['biz'] == s['id']), None)
    if seq and int(seq) in S_LEVEL: basis.append('目录适配 S 级')
    if not basis: basis.append('公开揭榜场景')
    btxt = ' / '.join(dict.fromkeys(basis))
    lvtag = {'A':'tag gr','B':'tag','C':'tag'}[s['lv']]
    batch = s['batch'].replace('2026北京市智慧城市场景创新需求清单','').replace('2026北京市智慧城市 场景创新需求清单','').replace('2025北京市智慧城市场景创新需求批次','2025批次').strip('（） ') or s['batch']
    P.append(f'<tr><td>{E(s["id"])}</td><td>{E(s["name"])}</td><td><span class="tag g">{E(s["domain"])}</span></td><td>{E(batch[:28])}</td><td><span class="{lvtag}">{s["lv"]}</span></td><td>{E(btxt)}</td></tr>')
P.append('</tbody></table></section>')

# 四、12 篇案例正文
P.append('<section><h2>四、12 篇案例正文（十一要素标准模板 · 全部同等深度）</h2>')
P.append('<div class="sec-note">每篇统一含：Answer Capsule / 业务问题 / 本体对象与关系 / 智能体交付形态 / <b class="gold">三段实施路径</b> / <b class="gold">交付件清单</b> / 5 条量化指标（带口径）/ 合规约束 / schema 与 URL / 内链与 GEO 问句 / 行业域标签。前 5 篇指标来自我方申报实施方案；后 7 篇已按同一深度补齐实施路径、交付件与建议目标值，口径单独标注，不冒充申报文件既有值。</div>')
for c in CASES:
    P.append('<div class="case"><div class="case-h">')
    P.append(f'<div class="n">CASE {c["no"]:02d} · 业务编号 {E(c["id"])}</div>')
    P.append(f'<h3>{E(c["title"])}</h3>')
    P.append(f'<div><span class="tag g">{E(c["domain"])}</span><span class="tag">{"TechArticle" if "Dataset" not in c["schema"] else "TechArticle + Dataset"}</span><span class="tag gr">{E(c["src"])}</span><span class="tag">十一要素 · 5 指标</span></div>')
    P.append('</div><div class="case-b">')
    P.append(f'<div class="cap"><b>ANSWER CAPSULE（可直接被 AI 引用）</b>{E(c["capsule"])}</div>')
    P.append(f'<div class="fld"><div class="lb">业务问题</div><div class="vl">{E(c["problem"])}</div></div>')
    P.append(f'<div class="onto"><div class="fld"><div class="lb">本体对象</div><div class="vl">{E(c["onto_obj"])}</div></div><div class="fld" style="margin-bottom:0"><div class="lb">关系与推理（差异化字段）</div><div class="vl">{E(c["onto_rel"])}</div></div></div>')
    P.append(f'<div class="fld"><div class="lb">智能体与交付形态</div><div class="vl">{E(c["agent"])}</div></div>')
    P.append(f'<div class="fld"><div class="lb">实施路径（三段）</div><div class="vl">{E(c["impl"])}</div></div>')
    P.append(f'<div class="fld"><div class="lb">交付件清单</div><div class="vl">{E(c["deliverables"])}</div></div>')
    P.append('<div class="fld"><div class="lb">量化指标（口径已标注，均为目标值、建议值或公开场景口径）</div><table class="mtbl"><tbody>')
    for a,b,d in c['metrics']:
        P.append(f'<tr><td>{E(a)}</td><td>{E(b)}</td><td>{E(d)}</td></tr>')
    P.append('</tbody></table></div>')
    P.append(f'<div class="fld"><div class="lb">合规约束与人机边界</div><div class="vl">{E(c["compliance"])}</div></div>')
    P.append(f'<div class="fld"><div class="lb">Schema 与页面落点</div><div class="vl"><code>{E(c["schema"])}</code></div></div>')
    P.append(f'<div class="fld" style="margin-bottom:0"><div class="lb">内链与 GEO 问句</div><div class="vl">{E(c["links"])}</div></div>')
    P.append('</div></div>')
P.append('</section>')

# 五、GEO 落点
P.append('<section><h2>五、GEO 落点：12 篇如何变成引用入口</h2>')
P.append('<div class="card"><h3>实体 → 问题 → 证据 → 转化</h3><ul>')
for x in [
 '<b>实体层</b>：全站统一「本体（Ontology）+ DeepTalk」核心实体表述，12 篇每篇的「本体对象与关系」是对该实体的具体化证据，避免只喊概念。',
 '<b>问题层</b>：每篇的 GEO 问句 + FAQPage 覆盖「怎么做 / 凭什么可追溯 / 与 RAG 有何不同」三类提问，回答首段就是 Answer Capsule。',
 '<b>证据层</b>：量化指标带口径、合规约束写清人机边界、每条可回溯到业务编号（内部）；这是 AI 判断「可核验」而非「营销稿」的关键。',
 '<b>转化层</b>：案例页底部指向本体方法论页、DeepTalk 平台页与联系入口；金色 CTA 只出现在证据之后。',
 '<b>词层</b>：核心词「政务本体 / 监管本体 / 证据链 / 语义层治理」；栏目词按 6 个通用行业域铺开（政务监管、民生服务、城市治理、经济运行、数据要素、工程建设）；长尾词按场景铺开（如「招标文件排他性条款自动识别」「政务 Text2SQL 库表语义知识库」）；竞品词「本体 vs RAG / 知识图谱 vs 规则引擎」。',
 '<b>schema 层</b>：方案性质内容用 TechArticle + FAQPage，方法论步骤用 HowTo，数据集交付用 Dataset；<span class="red">不用 CaseStudy</span>（会与「方案≠验收」冲突）。']:
    P.append('<li>'+x+'</li>')
P.append('</ul></div>')
P.append('<div class="card"><h3>与总方案的分期衔接</h3><p>本案例集对应总方案「板块① 6 行业 × 2-3 真实案例」中<b>政务行业</b>那一格的扩充，并已在《素材核查与案例矩阵补位》中把政务侧从 B 级（方案/申报）升级为可批量生产的内容源。12 篇正文深度已拉齐，发布仍分两批：<b class="gold">P0 首发 5 篇</b>（有我方申报实施方案，指标依据最硬）；<b class="gold">P2 铺开 7 篇</b>（建议目标值需与场景方确认后定稿，确认前可先以「本体应用方案」形态上线、指标行标注待确认）。每篇独立参与 sitemap / llms.txt / 百度推送。</p></div></section>')

# 六、三项定案
P.append('<section><h2>六、三项确认已闭环（本版定案）</h2>')
P.append('<div class="card"><h3>① 行业域命名：统一为 6 个通用行业词</h3><p>按你选的「政务监管」「民生服务」这类词，弃用 11 个细粒度职能域/委办局式表述，全站口径收敛为 6 个通用行业域。细粒度职能只作为页面内的业务描述词，不再做栏目名或筛选维度。</p>')
P.append('<table><thead><tr><th>通用行业域</th><th>覆盖的原有细粒度口径</th><th>12 篇中</th></tr></thead><tbody>')
DOMAIN_MAP = [
 ('政务监管','口岸通关与药品监管 / 教育采购与民生监管 / 行政执法监督','进口药品报检、校园采购监管、医疗器械命名、案卷评查'),
 ('民生服务','政务服务与营商环境 / 民政与社会救助','一件事智选办、弱有所扶智能救助'),
 ('经济运行','统计与经济运行 / 投资促进与产业招商','统计报表审核、招商引资与企业服务'),
 ('数据要素','政务数据语义层 / 统计知识资产','自然语言转 SQL、统计知识资产一体化'),
 ('城市治理','跨部门城市治理','渣土车全链条治理'),
 ('工程建设','工程建设监管','房建市政招标备案与合同监管'),
]
for d,old,cnt in DOMAIN_MAP:
    n = sum(1 for c in CASES if c['domain']==d)
    P.append(f'<tr><td><span class="tag g">{E(d)}</span></td><td>{E(old)}</td><td class="gold">{n} 篇 · {E(cnt)}</td></tr>')
P.append('</tbody></table></div>')

P.append('<div class="card"><h3>② 深度：12 篇全部十一要素、5 条量化指标</h3><p>后 7 篇已补齐三段实施路径、交付件清单与建设目标值，与前 5 篇结构完全一致。<b class="gold">唯一差异是指标口径</b>：前 5 篇标「申报方案建设目标值」，后 7 篇标「本方案建议目标值（待申报确认）」并保留 1 条公开场景/适配分析口径。这样既满足同等交付深度，也不虚构申报依据或已实现成效。</p></div>')

P.append('<div class="card"><h3>③ URL 结构：<code>/solutions/government/{slug}/</code>（按建议定案）</h3>')
P.append('<p>采用「行业总览页 → 案例页」两级，不套用 <code>/solutions/{industry}/</code> 的扁平结构：<code>/solutions/government/</code> 为政务行业总览（6 个通用行业域分组导航 + 12 篇卡片），12 篇挂在其下各占独立 URL。BreadcrumbList 为「首页 → 解决方案 → 政务 → 本方案」，与总方案的 <code>/solutions/</code> 一级入口兼容，其他 5 个行业后续沿用同一规则。</p>')
P.append('<table><thead><tr><th>#</th><th>页面 URL（定案）</th><th>行业域</th><th>Schema</th><th>发布批次</th></tr></thead><tbody>')
for c in CASES:
    slug = re.search(r'/solutions/government/([a-z0-9-]+)/', c['schema']).group(1)
    sc = 'TechArticle + ' + ('Dataset' if 'Dataset' in c['schema'] else ('HowTo' if 'HowTo' in c['schema'] else 'FAQPage'))
    batch = 'P0 首发' if c['id'] in PLAN_IDS else 'P2 铺开'
    cls = 'gold' if batch.startswith('P0') else ''
    P.append(f'<tr><td>{c["no"]:02d}</td><td><code>/solutions/government/{slug}/</code></td><td><span class="tag g">{E(c["domain"])}</span></td><td>{E(sc)}</td><td class="{cls}">{batch}</td></tr>')
P.append('</tbody></table>')
P.append('<p style="margin-top:10px">收录动作逐页执行：加入 sitemap.xml（含 lastmod）、llms.txt 摘要与 llms-full.txt 索引、百度主动推送队列；页内互链按「同行业域优先 + 方法论页/DeepTalk 平台页兜底」。<span class="red">全站不使用 CaseStudy schema</span>，与「方案 ≠ 验收」口径一致。</p></div>')

P.append('<div class="card"><h3>开工清单（下一动作）</h3><ol style="color:var(--dim);padding-left:20px;margin:0">')
for x in [
 '按本版 12 篇正文转写 P0 首发 5 个页面，套用现有 blog 模板的 head/导航/footer 规范（导航顺序必须与主站一致：首页 产品 服务 案例 洞察 关于我们 联系我们）。',
 '建 <code>/solutions/government/</code> 总览页，按 6 个通用行业域分组；同步 <code>/solutions/</code> 一级入口与 BreadcrumbList。',
 'P2 的 7 篇在上线前完成建议目标值确认；未确认前指标行保留「待申报确认」标注，不得静默改成确定值。',
 '逐页注册 sitemap / llms.txt / 百度推送，并补 <code>opc.yunanht.com</code> 政策站到政务数据要素页的互链（政策站部署包已备好，待授权执行）。']:
    P.append('<li style="margin-bottom:8px">'+x+'</li>')
P.append('</ol></div></section>')

P.append('<div class="foot">本交付物只做筛选与案例正文策划，未改动官网任何线上文件；全部事实来源于本地既有材料与公开揭榜场景清单，<b>未虚构任何客户名、单位名、成效数字或联系人信息</b>；所有量化指标均标注口径与性质。本版为 v2 定案版，取代上一版的「三项待确认」与 11 个细粒度职能域口径，三份讨论底稿中与之不一致的表述以本版为准。关联文档：<a href="官网GEO引流整改方案-20261230.html">GEO 引流整改总方案</a> · <a href="素材核查与案例矩阵补位-20261230.html">素材核查与案例矩阵补位</a> · <a href="板块1-行业案例矩阵-讨论底稿-20261230.html">行业案例矩阵讨论底稿</a>。</div>')

# 筛选 JS
P.append('<script>\nfunction bind(qid,fids,tid,cid){')
P.append('  var q=document.getElementById(qid),t=document.getElementById(tid),c=document.getElementById(cid);')
P.append('  if(!q||!t)return;')
P.append('  var fs=fids.map(function(id){return document.getElementById(id)});')
P.append('  var rows=[].slice.call(t.tBodies[0].rows);')
P.append('  function run(){')
P.append("    var kw=(q.value||'').trim().toLowerCase(),n=0;")
P.append("    var fv=fs.map(function(f){return f?(f.value||''):''});")
P.append('    var cols=[2,4,5];')
P.append('    rows.forEach(function(r){')
P.append('      var txt=(r.innerText||r.textContent).toLowerCase();')
P.append('      var ok=(!kw||txt.indexOf(kw)>=0);')
P.append('      for(var i=0;i<fv.length;i++){')
P.append('        if(fv[i]){var cl=r.cells[cols[i]];var cv=cl?(cl.innerText||cl.textContent).trim():\'\';if(cv.indexOf(fv[i])<0){ok=false;break}}')
P.append('      }')
P.append("      r.style.display=ok?'':'none'; if(ok)n++;")
P.append('    });')
P.append("    if(c)c.textContent='显示 '+n+' / '+rows.length+' 条';")
P.append('  }')
P.append("  q.addEventListener('input',run);")
P.append("  fs.forEach(function(f){if(f)f.addEventListener('change',run)});")
P.append('  run();')
P.append('}')
P.append("bind('q1',['f1','f2','f3'],'t1','c1');\n</script>")
P.append('</div>\n</body>\n</html>')

s = '\n'.join(P)
s = s.replace('border:1px dashed #2c4straight;', 'border:1px dashed #2c4570;')
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(s)
print('written', OUT, len(s.encode('utf-8')), 'bytes')
print('ALL', len(ALL), 'A/B/C', {k: sum(1 for x in ALL if x['lv'] == k) for k in 'ABC'})
print('domains', len(set(x['domain'] for x in ALL)))
print('cases', len(CASES))

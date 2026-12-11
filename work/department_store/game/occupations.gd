extends RefCounted

const Rules = preload("res://round_rules.gd")
const SENSE_CD := 10.0
const AUDIT_CD := 12.0
const QUICK_LOAD_CD := 18.0
const AUDIT_HOLD := 1.5

static var definitions := {
	"杀意感知": {"hunter":true, "cooldown":SENSE_CD,
		"title":"锁定方向", "binding":"自动 · 每 %d 秒" % SENSE_CD,
		"tip":"循红色弧线转身，再检查那个方向的货架。"},
	"验货员": {"hunter":true, "cooldown":AUDIT_CD,
		"title":"成组抽检", "binding":"按住 F  %.1f 秒" % AUDIT_HOLD,
		"tip":"框住 6 米内 2 至 4 件同款货。验出异样后再逐件排查。冷却 %d 秒。" % AUDIT_CD},
	"火力大师": {"hunter":true, "cooldown":QUICK_LOAD_CD,
		"title":"快速装填", "binding":"F  快换弹匣",
		"tip":"常态双倍射速，少弹时按 F 从备弹补满。冷却 %d 秒，最后 %d 秒进入无限弹。" % [QUICK_LOAD_CD,Rules.MASTER_FRENZY]},
	"伪装师": {"hunter":false, "cooldown":0.0,
		"title":"涂鸦与摆姿", "binding":"F  缩小   E  定身   P  画板",
		"tip":"空格加单击取景色，Ctrl+1–6 换色。左键补纹，右拖环看，V 退远试藏。"},
	"逃生专家": {"hunter":false, "cooldown":0.0,
		"title":"撤离货区", "binding":"F  安全瞬移",
		"tip":"每轮一次。落点周围 50 米内无抓捕者，找不到落点时保留机会。"},
	"躲猫猫专家": {"hunter":false, "cooldown":0.0,
		"title":"利用高差", "binding":"Shift  疾跑   空格 ×2",
		"tip":"以小猫入场，跳上柜顶再按 E 悬停。首发命中最多打掉第一段生命。"},
	"复制专家": {"hunter":false, "cooldown":0.0,
		"title":"留下替身", "binding":"F  原地复制",
		"tip":"在可落位的地面留下同款，再绕到另一组真货旁。每轮可留两个。"},
	"模型专家": {"hunter":false, "cooldown":0.0,
		"title":"临场改装", "binding":"F  随机换形",
		"tip":"每轮一次。留出身边空间再变形，拿到新货样后寻找同类。"},
}

static func pool(hunter: bool) -> Array:
	return definitions.keys().filter(func(job): return definitions[job].hunter==hunter)

static func display_name(job: String) -> String:
	return "涂鸦师（伪装师）" if job=="伪装师" else job

static func cooldown(job: String) -> float:
	return definitions[job].cooldown if definitions.has(job) else 0.0

extends RefCounted

# Paint planes are in the original article's coordinates, measured from its feet.
const ITEMS := {
	"crate":{"title":"周转筐","hint":"日杂壁架下层、收货分拣架","face":Vector3(.354,.175,0),"size":Vector2(.36,.22),"normal":Vector3.RIGHT},
	"stool":{"title":"木矮凳","hint":"试衣人台旁、茶座或三楼阅览桌边","face":Vector3(0,.452,0),"size":Vector2(.42,.39),"normal":Vector3.UP},
	"cooler":{"title":"方保温箱","hint":"收货冷货区、三楼包裹寄存处","face":Vector3(0,.21,.247),"size":Vector2(.48,.24)},
	"basin":{"title":"搪瓷脸盆","hint":"日杂矮架、靠墙搪瓷货架的下层","face":Vector3(0,.048,0),"size":Vector2(.208,.208),"normal":Vector3.UP},
	"tin":{"title":"铁皮饼干盒","hint":"糕点货架、茶点边柜、钟表修配桌","face":Vector3(0,.301,0),"size":Vector2(.27,.27),"normal":Vector3.UP},
	"carton":{"title":"封口纸箱","hint":"收货高架底托、三楼打包桌旁","face":Vector3(-.13,.20,.273),"size":Vector2(.16,.09)},
	"truck":{"title":"两轮手推车","hint":"收货磅秤旁、二楼交接桌边","face":Vector3(0,.775,-.124),"size":Vector2(.22,.107)},
	"basket":{"title":"竹编提篮","hint":"日用矮架、茶庄礼品架、三楼阅览桌","face":Vector3(0,.150,.235),"size":Vector2(.13,.073)},
	"flask":{"title":"暖水瓶","hint":"开水间备品架、候座续水台","face":Vector3(0,.212,.125),"size":Vector2(.098,.064)},
	"plant":{"title":"盆栽万年青","hint":"一楼入口、茶庄候座、三楼书刊或箱包区窗边","face":Vector3(0,.503,.163),"size":Vector2(.124,.076)},
	"bin":{"title":"脚踏垃圾桶","hint":"包货台、收货间或开水间墙边","face":Vector3(0,.395,.207),"size":Vector2(.158,.073)},
	"suitcase":{"title":"硬壳旅行箱","hint":"三楼箱包部的两座阶梯展台，低台朝过道的一排","face":Vector3(.051,.218,.178),"size":Vector2(.137,.060)},
	"periodical":{"title":"一摞山城画报","hint":"三楼文学书刊架和窗边画报架前的矮台","face":Vector3(0,.126,.105),"size":Vector2(.31,.101),"normal":Vector3.UP},
	"umbrella":{"title":"收拢的晴雨伞","hint":"三楼晴雨伞柜和旅行用品部的补货伞架","face":Vector3(0,.622,.105),"size":Vector2(.086,.072)},
	"board":{"title":"折叠告示牌","hint":"营业厅入口、二楼挑廊的通道侧边","face":Vector3(0,.605,.045),"size":Vector2(.38,.39)}
}

# 完整范例

范例只示范**结构与密度**，不要照抄角色与招式。角色来自用户素材或用户描述。

---

## 范例 1：两张参考图 → 双人对打（Ref2VA）

用户输入：`图1 是女主，图2 是反派，竹林，女主双短刀，反派长棍，反派先攻，最后女主缴械。8 秒。`

### 判定

两张图 → 默认约定：`<Picture 1>` = 角色 A（女主），`<Picture 2>` = 角色 B（反派），即对打双方 → Ref2VA。

### ① 原始武打镜头设计提示词

```text
【模式判定】2 张参考图 → 双主体对打（图1=A，图2=B）→ H3 Ref2VA
【时长与画幅】8 秒，16:9
【锁定假设】B 先攻压制；A 以短兵钻身、抓空档缴械收束；写实武侠档，无光效

【角色 A】女，双短刀
- 体型：中等偏瘦，动作轻快，与 B 的魁梧形成反差
- 面部发型：长黑发束高马尾，额前碎发
- 服装：灰蓝短打劲装，束袖口，小臂皮护具，下摆过膝
- 兵器：右手反握短刀一把、左手正握一把；腰后另有一把备用（本段不取）
- 一致性锚点：高马尾、灰蓝短打束袖、双手各一柄短刀、身形精悍

【角色 B】男，长棍
- 体型：魁梧宽肩，比 A 高一头
- 面部发型：寸头，左眉一道旧疤
- 服装：赤膊外罩灰褐皮甲，束腰，绑腿
- 兵器：齐眉长棍，双手握持，棍尾包铁
- 一致性锚点：寸头带疤、灰褐皮甲赤膊、双手横持包铁长棍、体格魁梧

【场景】竹林，晨雾
- 空间：开阔，竹子成簇，地面湿土 + 落叶
- 障碍：画面右侧三米处一丛密竹（终结撞击点）
- 光源：侧逆光，雾气形成光柱
- 声底：竹叶沙沙、湿土脚步、雾中回声

【镜头 1】时长 8.0s ｜ 职责：建立空间 + 压制 + 空档 + 缴械收束
- 景别与机位：中全景侧面平移起幅，切近景看清接触，再切低位中景收束
- 空间读数：A 在画面左、B 在右、相距 3.0 米、双方离地 0、A 双刀低垂、B 棍横于胸
- 动作分解：
    0.0–0.8s  B 起手：后脚蹬地、重心前压、棍抬过右肩，A 后脚撤半步、双刀收至胸前
    0.8–1.6s  B 发力：转胯送肩，棍自上而下劈向 A 头顶偏右
    1.6–1.8s  接触：A 左刀上架、右刀斜压，棍被斜引滑开，接触点火星迸出，A 双臂震颤、退半步
    1.8–2.8s  B 追击：不停手，棍尾反抽 A 左肋；A 侧身让过，棍尖擦过她腰侧衣料，布口撕开
    2.8–3.6s  A 钻身：踏前一步贴进到 0.8 米，进入 B 的棍长死区，B 棍来不及回收
    3.6–4.6s  A 发力：右刀反手削 B 持棍手背，左刀压住棍身，B 手背中刀、手指松开
    4.6–5.4s  缴械：A 左刀挑起棍身、右刀背砸棍尾，长棍脱手旋转飞出，插进右侧竹丛
    5.4–6.4s  B 反应：闷哼、左手捂手背、右拳横扫反击，A 下潜让过
    6.4–7.4s  A 收势：起身，双刀一正一反架在 B 颈侧十厘米处停住，B 仰头、双手停在半空
    7.4–8.0s  落幅：A 呼吸急促、刀尖轻颤，雾中竹叶飘落，B 膝盖微屈
- 接触点与物理：棍劈被斜引（刃口斜交，非硬磕）；A 退半步约 0.3 m；棍尾擦腰撕布；刀背砸棍尾致脱手；棍飞行 2 米插竹
- 防穿模：贴进后 A 在 B 的右前方、A 左肩对着 B 胸口（前后层级明确）；刀走 B 持棍手外侧；棍长 1.8 m 与 0.8 m 贴进距离自洽；所有劈砍路径走侧向
- 运镜：横移跟随 B 的第一劈 → 切近景看手背中刀 → 切低位中景收束，全程实时，靠连打密度压节奏
- 声音：棍风、木棍与金属相击、布帛撕裂、闷哼、竹丛被撞的沙沙

【串联与转换说明】本段为单生成单元（8 秒，含 2 个内部切点）。若用户要续拍，第二段从"A 刀架颈侧"这一帧起接，不重新站位。
```

### ② MiniMax H3 视频生成提示词

```text
subject_definitions:
<Subject 1> is the woman in <Picture 1>, with a long black ponytail, a gray-blue short fighting jacket with bound cuffs, leather forearm guards, and a short blade in each hand.
<Subject 2> is the man in <Picture 2>, with a shaved head, an old scar across his left brow, a bare torso under a gray-brown leather vest, and a long iron-capped staff.

summary:
[reference generation] An eight-second bamboo-forest exchange in which <Subject 2> opens with an overhead staff strike, <Subject 1> survives the pressure, closes inside the staff's reach, cuts his weapon hand, and disarms him. Both identities and costumes follow the reference images.

retention_analysis:
<Subject 1> (appears in [Shot 1], [Shot 2], [Shot 3]): fully_preserved - ponytail, gray-blue jacket, forearm guards, and twin short blades are retained.
<Subject 2> (appears in [Shot 1], [Shot 2], [Shot 3]): fully_preserved - shaved head, brow scar, leather vest, and iron-capped staff are retained.

detailed_description:
The target video is cinematic live-action with cool dawn light, drifting mist, and desaturated green bamboo.
[Shot 1] A medium-wide side tracking shot establishes the grove: <Subject 1> on screen left with both blades low, <Subject 2> on screen right with the staff held across his chest, three meters apart on wet soil. <Subject 2> drives off his rear foot, turns his hips, and brings the staff down toward her head. She lifts her left blade to meet it and angles her right blade across; the staff slides off the crossed blades, orange sparks burst at the contact point, both of her forearms shake, and she skids back half a step. He does not reset; he whips the iron-capped butt of the staff toward her left ribs. She turns her torso and the cap grazes past her waist, tearing a short slit in her jacket.
[Shot 2] At 00:02.800, the camera cuts to a close shot. She steps in to half a meter, inside the staff's reach, her left shoulder toward his chest. His staff is still extended past her and cannot be pulled back in time. She slides her right blade across the back of his weapon hand and pins the staff shaft down with her left blade. His fingers open; blood wells along the cut.
[Shot 3] At 00:04.600, the camera cuts to a low-angle medium shot at fast speed. She hooks the shaft upward with her left blade and snaps her right blade flat against the iron cap. The staff spins out of his hands, turns twice in the air, and plants itself upright in a bamboo cluster two meters away. He grunts and swings a wild backhand; she drops under it and rises in front of him, both blades crossed ten centimeters from his throat. He lifts his chin, his hands frozen at chest height, his knees bending slightly. Mist drifts between them and torn leaves fall past the blades.

overall_soundscape: Bamboo stalks knock together in the wind while wet soil squelches under shifting feet. The staff cracks against crossed blades with a metallic ring, cloth tears at her waist, and the iron cap snaps the shaft out of his grip. The staff thuds into bamboo, leaves patter down, and both fighters breathe hard.

non_diegetic_music: N/A
```

---

## 范例 2：无参考图 → 文生（T2VA）

用户输入：`写一个 6 秒的徒手对打镜头，拳手对腿法高手，废弃仓库，拳手赢。`

```text
【模式判定】0 张参考图 → 文生视频 → H3 T2VA
【时长与画幅】6 秒，16:9
【锁定假设】A 拳手先压制；B 腿法高手以腿控距；A 抓 B 起腿后的半拍空档反击取胜；写实档

【角色 A】拳手
- 锚点：黑色短寸、深灰背心、缠手绷带、中等体格、前手高护
【角色 B】腿法高手
- 锚点：黑发束短尾、藏青宽松长裤、赤足、瘦高、双手低垂

【场景】废弃仓库，铁皮顶漏光，水泥地有灰尘与碎木
- 障碍：画面右侧货架（终结撞击点）、地面碎木板

【镜头 1】时长 6.0s ｜ 职责：建立空间 + 一记压制 + 反击 + 终结
- 景别与机位：中景侧面起幅，推近看接触，切低位看终结
- 空间读数：A 在画面左、B 在右、相距 1.6 米、离地 0
- 动作分解：
    0.0–0.6s  A 起手：后脚蹬地前冲半步，前手直拳探向 B 面门
    0.6–1.0s  B 防守：后仰让过，同时右腿提起——这是他的空档
    1.0–1.6s  A 发力：收前手、后手直拳跟着补上，打在 B 抬起的前臂上
    1.6–2.0s  接触：B 前臂被震偏，单腿支撑、重心不稳，退半步
    2.0–3.0s  B 反击：支撑腿蹬地，中鞭腿扫向 A 肋部；A 收肘护肋硬接
    3.0–3.6s  接触：A 被扫退一步，鞋底刮地，闷哼
    3.6–4.4s  A 反打：趁 B 腿未落地，切进半步，后手直拳打在下颌
    4.4–5.0s  B 受击：头偏、身体绕轴侧转、单脚落地失衡
    5.0–6.0s  A 终结：转胯送肩一记重拳打胸口，B 沿出拳直线后退两步撞上货架，铁架晃动、零件掉落
- 接触点与物理：下颌中拳后头部绕颈偏转；胸口重拳后退约 1.2 m 撞架
- 防穿模：A 始终在 B 正面偏左、拳头路径经 B 右侧下颌；两人间距不低于 0.5 m；货架在 B 正后方
- 运镜：固定中景 → 推近接触 → 切低位跟随后退
- 声音：拳风、闷响、脚步刮地、铁架晃动、零件落地
```

H3 提示词（T2VA）要点：`[Shot 1]` 写风格与开场构图 + 空间读数；`[Shot 2] At 00:03.600, the camera cuts to ...` 接住"A 被扫退、B 腿未落地"；`[Shot 3]` 只打一记终结。字段顺序 `integrated_multimodal_description` → `overall_soundscape` → `non_diegetic_music`。

---

## 范例 3：一张参考图 → 图生（I2VA）

用户输入：`这张图是我主角，让她打一场，8 秒。`

判定：一张图 → 图为**主角**，对手按反差补全（更壮、兵器更长）→ 若图是静态站姿，默认 I2VA（图作首帧）。

关键差异只有三点：

1. **第一句锁死图里的东西**：`The woman shown in <Picture 1> keeps the same face, hair, wardrobe, stance, and framing.`
2. **从图里的惯性往前接**：如果图里她已经半出拳，就写"她把这拳打完"，禁止"她抬起双拳准备战斗"。
3. **对手写明是补全的**：交付说明加一句"对手外观按提示词补全，可换图替换"。

---

## 三例的共同点

| 共同点 | 为什么必须有 |
|---|---|
| 每镜都写"相距几米 + 画面左右" | 没有空间读数，模型就会自由重排位置 |
| 每拍都能回答"打到哪、怎么防、结果是什么" | 这是"连贯"的定义 |
| 接触点写具体部位与角度 | 模型不知道"打中"是什么意思，只知道"拳到下颌、头偏" |
| 兵器长度与间距自洽 | 长棍 vs 0.8 米贴身，不写清楚必穿模 |
| 全片无慢动作，靠连打压节奏 | 慢放是节奏的敌人，快靠密度不靠降速 |
| 结尾是"还在动"的状态 | 冻帧一眼假 |

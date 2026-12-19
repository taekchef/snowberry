# 雪美的造型参考

Snowberry 的造型与表演为独立制作的非官方同人创作。下面列出查阅过的公开资料和据此观察到的细节。渲染和导出都能离线运行，仓库里没有这些原图、网页或游戏数据。

| 参考 | 用途 |
| --- | --- |
| [任天堂《集合啦！动物森友会》岛民名册，仓鼠](https://www.nintendo.com/jp/switch/acbaa/namelist/hamusuta.html) | 确认雪美，日文名 ゆきみ，英文名 Flurry |
| [Nookipedia 雪美图集](https://nookipedia.com/wiki/Flurry/Gallery) · [正面图](https://dodo.ac/np/images/4/4f/Flurry_NH_Model.png) | 按头宽对齐，核对脸颊最宽的位置、眼尾上翘、扁圆薄荷眉和浅粉色口鼻 |
| [角色立绘](https://dodo.ac/np/images/0/03/Flurry_NH.png) | 观察眼睛的一点高光、红毛衣花环、蓝色爪尖与毛发表面 |
| [桃子蛋糕](https://dodo.ac/np/images/3/38/NH_Flurry_Peach_Cake.jpg) · [流星](https://dodo.ac/np/images/f/fe/NH_Flurry_Shooting_Stars.jpg) | 对照笑眼与低垂眼皮的弧度 |
| [仓鼠合照](https://dodo.ac/np/images/8/82/NH_Hamsters.jpg) | 校对侧身轮廓和迈步时手脚的位置 |
| [草莓帽](https://nookipedia.com/wiki/Item%3AStrawberry_hat_%28New_Horizons%29) · [草莓裙](https://nookipedia.com/wiki/Item%3AStrawberry_dress_%28New_Horizons%29) | 核对帽檐、叶萼、领口和种子图案，适配仓鼠的头身比例 |

## 动作观察

| 参考画面 | 造型和表演 |
| --- | --- |
| [跑动、减速和转身](https://note.com/neekonyancatcat5/n/n78a132c91c6a) | 区分走路和快跑。快跑时躯干前倾，两爪向后，后脚收进衣摆。急停时先落脚，再让耳朵和帽叶回弹 |
| [睁眼和合眼](https://ameblo.jp/0o0mao0o0/entry-12620773914.html) · [半睁和仰头](https://ameblo.jp/nonbiritaim/entry-12733450389.html) | 常态保持单点高光，闭眼露出桃色上眼睑，外眼角的睫毛向下收 |
| [读图鉴、笑眼和吃惊](https://ameblo.jp/haru-no-hana-saku/entry-12711050633.html) | 把图鉴放低，抬头时另一只手放下。惊讶时保留深色眼圈和外睫毛，浅色中心约占眼睛直径的三分之二 |
| [伸展运动](https://9849beemaku.blog.fc2.com/blog-entry-2061.html) · [担心](https://ameblo.jp/doumori423/entry-12825654240.html) | 用力时眼睛挤成相向的尖角，犹豫时嘴角向下 |
| [看蝴蝶](https://ameblo.jp/doumori423/entry-12924772269.html) · [浇花](https://note.com/mn33kiw/n/n8fc377b4ef42) | 抬头时视线先走，耳朵跟着转。观察花朵时微微躬身，鼻尖朝花瓣靠近 |
| [广场唱歌](https://www.crystal-dreams.us/?p=8075) · [生日庆祝](https://dmr2021.hatenablog.com/entry/2022/04/23/073000) | 轮换抿嘴、小圆口和上尖下圆的张口。双臂随重心起伏，花朵与音符独立飘动 |

这些画面提供了表情和姿态线索。动画时长、速度区间、动作触发条件和运动曲线由本项目设计。急停时吃惊、单击送心和双击害羞是为桌面交互创作的组合。

## 怎么复核

在离线工作室里选择「雏菊毛衣」，进入「模型展示」并回到正面。眼睛中心间距在模型中是 0.974，脸颊最宽处约为 2.14，比例约 45.5%。头部在眼睛以下最宽，下颌底部较平。只有草莓装带帽子，帽身和叶子会跟随头部动作。具体参数保存在 `art/face.py`、`art/body.py` 与 `art/outfit.py`。

切换白模或网格可以检查侧脸的口鼻起伏、耳窝与手臂连接处。网页为小屏幕抽取部分网格线。要检查完整网格、顶点色和控制器，可在 Blender 中打开相应的 `.blend`。

两套服装共用 32 段指针动作和 16 段跟随反应。上移踮脚、下移探路、斜上扑腾、斜下滑翔、悬空踢腿和落地回弹是为鼠标轨迹设计的动作。上抬时先转脸再蹬脚，悬挂时身体和脚尖错开节拍，松手后先屈膝再站稳。32、48 像素的预制指针使用单独渲染的小尺寸造型，加粗眼尾、嘴角和深色线条，放大高光，保留爪尖的蓝色。自选视角使用 WebGL 着色，柔光、绒毛和针织细节与 Cycles 画面会有差异。图标均由本项目的 SVG 路径绘制。

模型、眼嘴图形、动画、道具、展台、配乐和工具代码均由本项目生成或编写。未使用游戏数据文件，也未收录第三方作者的模型、动画或指针文件。任天堂及相关权利人保留其角色、美术与商标权利。

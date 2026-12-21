# 雪美的造型参考

Snowberry 的造型与表演为独立制作的非官方同人创作。下面列出查阅过的公开资料和据此观察到的细节。渲染和导出都能离线运行，仓库里没有这些原图、网页或游戏数据。

| 参考 | 用途 |
| --- | --- |
| [任天堂《集合啦！动物森友会》岛民名册，仓鼠](https://www.nintendo.com/jp/switch/acbaa/namelist/hamusuta.html) | 确认雪美，日文名 ゆきみ，英文名 Flurry |
| [Nookipedia 雪美图集](https://nookipedia.com/wiki/Flurry/Gallery) · [正面图](https://dodo.ac/np/images/4/4f/Flurry_NH_Model.png) | 按头宽对齐，核对脸颊最宽的位置、眼尾上翘、扁圆薄荷眉和浅粉色口鼻 |
| [角色立绘](https://dodo.ac/np/images/0/03/Flurry_NH.png) | 观察眼睛的一点高光、红毛衣花环、蓝色爪尖与毛发表面 |
| [斜侧视图](https://dodo.ac/np/images/2/2c/Flurry_NH_2.png) · [岛上画面](https://cdn-ak.f.st-hatena.com/images/fotolife/a/akirapuch/20200805/20200805081754.jpg) | 对照前额到耳根的过渡、后脑弧度和下颌与领口交叠的位置 |
| [桃子蛋糕](https://dodo.ac/np/images/3/38/NH_Flurry_Peach_Cake.jpg) · [流星](https://dodo.ac/np/images/f/fe/NH_Flurry_Shooting_Stars.jpg) | 对照笑眼与低垂眼皮的弧度 |
| [仓鼠合照](https://dodo.ac/np/images/8/82/NH_Hamsters.jpg) | 校对侧身轮廓和迈步时手脚的位置 |
| [草莓帽](https://nookipedia.com/wiki/Item%3AStrawberry_hat_%28New_Horizons%29) · [草莓裙](https://nookipedia.com/wiki/Item%3AStrawberry_dress_%28New_Horizons%29) | 核对帽檐、叶萼、领口和种子图案，适配仓鼠的头身比例 |

观察口鼻的起伏时，分别用[跑动](https://assets.st-note.com/production/uploads/images/22118569/picture_pc_ee841c342335954fba51b4b9a2e26295.png?width=1200)、[转身](https://www.crystal-dreams.us/Random/ACNH/2878.png)、[对话](https://cdn-ak.f.st-hatena.com/images/fotolife/a/akirapuch/20200805/20200805081754.jpg)和[唱歌](https://blog-imgs-148.fc2.com/9/8/4/9849beemaku/20210531170047084.jpg)的侧面画面互相核对。头部位置根据眼睛、眉毛、耳根与外轮廓估计，不能从单张图确定完整的三维形状。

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

想看侧脸，可以把[闻花的第 21 帧](https://taekchef.github.io/snowberry/studio.html?outfit=daisy&clip=inspect&frame=21&yaw=-58&pitch=2&rate=0.5)拖到[接近正侧面](https://taekchef.github.io/snowberry/studio.html?outfit=daisy&clip=inspect&frame=21&yaw=-85&pitch=4&rate=0.5)。眼下微微向内，两颊留着圆度。沿着额头往下，口鼻向前鼓起，下唇再收回下巴。嘴角贴合这段弧面，嘴边的粉色沿着毛色渐隐。按播放，她会闭着眼睛轻嗅两次，再抬头睁眼。

把[转身时的耳朵](https://taekchef.github.io/snowberry/studio.html?outfit=daisy&clip=arrow&frame=1&yaw=70&pitch=10)拖到正侧面。正面圆圆的粉色耳窝逐渐变窄，最后被白色耳缘遮住。快跑时耳朵会前后轻摆，耳根留在头上。游戏的某些侧面画面中，远侧耳尖会显得更低。

3.1 加厚了后脑和下巴，耳朵下方的脸颊往上收，给毛衣领口留出空间。再看[往上提](https://taekchef.github.io/snowberry/?clip=rise&outfit=daisy&rate=0.5#actions)的仰头。头部绕着靠近领口的支点转动，身体先承接动作，耳朵和帽叶稍晚停下。逐帧的几何检查见[构建与验证](VERIFY.md)。

「不可用」的两秒里有几次表情变化。第 13 帧[举爪摇头](https://taekchef.github.io/snowberry/?clip=unavailable&outfit=daisy&frame=13#actions)，第 22 帧[仰脸抗议](https://taekchef.github.io/snowberry/studio.html?outfit=daisy&clip=unavailable&frame=22&yaw=44&pitch=-6&rate=0.25)，第 28 帧[嘴角往下垂](https://taekchef.github.io/snowberry/studio.html?outfit=daisy&clip=unavailable&frame=28&yaw=-40&pitch=10&rate=0.5)，第 37 帧[垂下眼尾](https://taekchef.github.io/snowberry/studio.html?outfit=daisy&clip=unavailable&frame=37&yaw=-6&pitch=9&rate=0.5)，放下爪子，嘴巴收回小小的 W 形。

在[悬空踢腿的第 17 帧](https://taekchef.github.io/snowberry/studio.html?outfit=berry&clip=tug&frame=17)放大看看眉毛。抬眉时，眉毛会顺着额头曲面转动，保留内侧的圆弧。把进度条拉回第 7 帧，可以对比她摆向另一边、睁着眼睛时的表情。

正面按脸颊最宽处对齐，比较耳尖到脚底的全高。游戏模型图与 3.1 雏菊毛衣的全高均约为脸宽的 1.72 倍。下巴与领口交界最窄处的宽度，游戏模型图约占脸宽的 70.9%，项目从 3.0 的 64.3% 调到了 3.1 的 70.1%。测量以透明度达到 50% 的像素为界。

斜侧面仍有差异。游戏立绘约向左转 39°，全高约为画面中脸宽的 1.60 倍。两版转台第 44 帧都向左转 37.5°，这个比例从 3.0 的 1.80 降到 3.1 的 1.69，仍显得稍修长。立绘和转台的姿势、镜头不同，这组数值只能用来观察轮廓。可在[工坊中转动模型](https://taekchef.github.io/snowberry/studio.html?outfit=daisy&clip=arrow&frame=1&yaw=-40&pitch=10&paper=night)，看看抬头和转身时脸颊与耳根的变化。

### 口鼻向前鼓起多少

把脸颊最宽处记作 100。在眼睛这层，后脑比前脸深。往下到嘴巴上方，口鼻比眼睛这层多伸出 11.5。再到下巴，前缘收回到和眼睛相近的位置。

| 3.1 头部横截面 | 局部高度 z | 宽度 | 向前 | 向后 |
| --- | ---: | ---: | ---: | ---: |
| 眼睛 | 0.07 | 90.5 | 44.2 | 48.1 |
| 口鼻 | −0.38 | 99.7 | 55.7 | 46.5 |
| 下巴 | −0.75 | 82.3 | 44.2 | 34.7 |

这些数值来自项目的两套 GLB。游戏截图只能核对外轮廓。运行 `python tests/check_gltf.py dist/Snowberry-Daisy.glb` 可以复测。[检查脚本](../tests/check_gltf.py) 在头部局部坐标中，用水平面与三角网格求交，从 `y = 0` 分别量到前后两端。测量不含耳朵、帽子和五官描线。

在 3D 工坊打开[闻花的第 23 帧](https://taekchef.github.io/snowberry/studio.html?outfit=daisy&clip=inspect&frame=23&yaw=-71&pitch=5&paper=night&clay=1&rate=0.5)，点「白模」对照同一角度的口鼻起伏。白模隐藏了五官的颜色和线条，保留模型的实际曲面。分享链接和拍照都会保留白模，导出的指针仍为彩色。

离线工作室的「模型展示」另有网格模式，可检查耳窝和手臂连接处。为方便小屏幕阅读，页面仅展示部分网格线。要检查完整网格、顶点色和控制器，可在 Blender 中打开相应的 `.blend`。

3.2 的五套服装共用 32 段指针动作、16 段跟随反应和 16 段表情。上移踮脚、下移探路、斜上扑腾、斜下滑翔、悬空踢腿和落地回弹是为鼠标轨迹设计的动作。上抬时先转脸再蹬脚，悬挂时身体和脚尖错开节拍，松手后先屈膝再站稳。32、48 像素的预制指针使用单独渲染的小尺寸造型，加粗眼尾、嘴角和深色线条，放大高光，保留爪尖的蓝色。自选视角使用 WebGL 着色，柔光、绒毛和针织细节与 Cycles 画面会有差异。图标均由本项目的 SVG 路径绘制。

## 3.2 的表演与面部检查

新版保留上表中的脸颊、口鼻、下巴比例。头部网格的上下端收成封闭顶点。眼眉、耳根、颈部和衣领要在倾斜、低头及相邻帧之间分别查看。模型自身的截面值可以复测，凭公开截图无法证明与游戏原始模型完全一致。

用户提供的截图用于观察眼尾、眉毛、口形、神态与发抖时的肢体关系。发抖时先缩肩，再让手掌和身子错拍轻颤，最后松开。扫帚、水壶、花苗和草莓跟随各自的控制器。动作、节拍和道具运动由工程编写。做法见 [表情](../art/feelings.py)、[日常动作](../art/chores.py) 和[动作表](ACTIONS.md)。

模型、眼嘴图形、动画、道具、展台、配乐和工具代码均由本项目生成或编写。未使用游戏数据文件，也未收录第三方作者的模型、动画或指针文件。任天堂及相关权利人保留其角色、美术与商标权利。

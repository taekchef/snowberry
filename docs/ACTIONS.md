# 动作索引

点表格里任意一个动作，直接在[官网图鉴](https://taekchef.github.io/snowberry/#actions)看它怎么动。可以换装、调速，暂停后用方向键逐帧看。前 32 个动作还可以试点指针的落点。

Blender 时间轴从第 1 帧开始，单段导出从 000 开始。每个区间包含两端，前 32 段按 20 fps 独立循环。坐标按 64 像素图像给出，左上角是原点。其他尺寸以包内 catalog.json 为准。

| 文件名 | 指针用途 | 动作 | 工程帧范围 | 时长 | Windows 位置 | 落点 |
| --- | --- | --- | --- | --- | --- | --- |
| arrow | 正常选择 | [招手问好](https://taekchef.github.io/snowberry/?outfit=berry&clip=arrow#actions) | 1–60 | 3.0 秒 | Arrow | (3, 13) |
| link | 链接选择 | [比个爱心](https://taekchef.github.io/snowberry/?outfit=daisy&clip=link#actions) | 61–100 | 2.0 秒 | Hand | (9, 15) |
| text | 文本选择 | [翻自然图鉴](https://taekchef.github.io/snowberry/?outfit=sailor&clip=text#actions) | 101–152 | 2.6 秒 | IBeam | (15, 30) |
| precision | 精确定位 | [瞄准星星](https://taekchef.github.io/snowberry/?outfit=honey&clip=precision#actions) | 153–192 | 2.0 秒 | Crosshair | (14, 28) |
| move | 移动 | [左右踏步](https://taekchef.github.io/snowberry/?outfit=lilac&clip=move#actions) | 193–224 | 1.6 秒 | SizeAll | (14, 28) |
| wait | 等待 | [打个盹](https://taekchef.github.io/snowberry/?outfit=berry&clip=wait#actions) | 225–284 | 3.0 秒 | Wait | (14, 28) |
| unavailable | 不可用 | [摇头提醒](https://taekchef.github.io/snowberry/?outfit=daisy&clip=unavailable#actions) | 285–324 | 2.0 秒 | No | (14, 28) |
| help | 帮助 | [歪头想想](https://taekchef.github.io/snowberry/?outfit=sailor&clip=help#actions) | 325–372 | 2.4 秒 | Help | (2, 16) |
| ew | 水平调整 | [左右拉伸](https://taekchef.github.io/snowberry/?outfit=honey&clip=ew#actions) | 373–408 | 1.8 秒 | SizeWE | (14, 28) |
| ns | 垂直调整 | [向上伸展](https://taekchef.github.io/snowberry/?outfit=lilac&clip=ns#actions) | 409–444 | 1.8 秒 | SizeNS | (16, 30) |
| nwse | 西北东南 | [左边够一够](https://taekchef.github.io/snowberry/?outfit=berry&clip=nwse#actions) | 445–480 | 1.8 秒 | SizeNWSE | (14, 28) |
| nesw | 东北西南 | [右边够一够](https://taekchef.github.io/snowberry/?outfit=daisy&clip=nesw#actions) | 481–516 | 1.8 秒 | SizeNESW | (14, 28) |
| grab | 抓取 | [张开双爪](https://taekchef.github.io/snowberry/?outfit=sailor&clip=grab#actions) | 517–556 | 2.0 秒 | 应用扩展 | (14, 29) |
| grabbing | 握紧 | [抱紧草莓](https://taekchef.github.io/snowberry/?outfit=honey&clip=grabbing#actions) | 557–596 | 2.0 秒 | 应用扩展 | (14, 29) |
| zoom-in | 放大 | [凑近看看](https://taekchef.github.io/snowberry/?outfit=lilac&clip=zoom-in#actions) | 597–640 | 2.2 秒 | 应用扩展 | (11, 24) |
| zoom-out | 缩小 | [拉远看看](https://taekchef.github.io/snowberry/?outfit=berry&clip=zoom-out#actions) | 641–684 | 2.2 秒 | 应用扩展 | (11, 24) |
| progress | 后台运行 | [转动风车](https://taekchef.github.io/snowberry/?outfit=daisy&clip=progress#actions) | 685–724 | 2.0 秒 | AppStarting | (2, 13) |
| pen | 手写输入 | [画小波浪](https://taekchef.github.io/snowberry/?outfit=sailor&clip=pen#actions) | 725–768 | 2.2 秒 | NWPen | (3, 41) |
| alternate | 备用选择 | [抬头仰望](https://taekchef.github.io/snowberry/?outfit=honey&clip=alternate#actions) | 769–808 | 2.0 秒 | UpArrow | (16, 15) |
| location | 位置选择 | [找到地点](https://taekchef.github.io/snowberry/?outfit=lilac&clip=location#actions) | 809–856 | 2.4 秒 | Pin | (13, 40) |
| person | 人员选择 | [礼貌鞠躬](https://taekchef.github.io/snowberry/?outfit=berry&clip=person#actions) | 857–904 | 2.4 秒 | Person | (2, 16) |
| copy | 复制 | [分出一份](https://taekchef.github.io/snowberry/?outfit=daisy&clip=copy#actions) | 905–944 | 2.0 秒 | 应用扩展 | (2, 16) |
| alias | 快捷方式 | [轻快转身](https://taekchef.github.io/snowberry/?outfit=sailor&clip=alias#actions) | 945–980 | 1.8 秒 | 应用扩展 | (2, 16) |
| context | 右键菜单 | [看看菜单](https://taekchef.github.io/snowberry/?outfit=honey&clip=context#actions) | 981–1028 | 2.4 秒 | 应用扩展 | (2, 16) |
| vertical-text | 竖排文本 | [竖读信笺](https://taekchef.github.io/snowberry/?outfit=lilac&clip=vertical-text#actions) | 1029–1072 | 2.2 秒 | 应用扩展 | (15, 30) |
| cell | 单元格 | [数小格子](https://taekchef.github.io/snowberry/?outfit=berry&clip=cell#actions) | 1073–1112 | 2.0 秒 | 应用扩展 | (15, 30) |
| col | 列宽调整 | [左右推推](https://taekchef.github.io/snowberry/?outfit=daisy&clip=col#actions) | 1113–1152 | 2.0 秒 | 应用扩展 | (14, 28) |
| row | 行高调整 | [托高放低](https://taekchef.github.io/snowberry/?outfit=sailor&clip=row#actions) | 1153–1192 | 2.0 秒 | 应用扩展 | (15, 30) |
| scroll | 全向滚动 | [画一个圈](https://taekchef.github.io/snowberry/?outfit=honey&clip=scroll#actions) | 1193–1240 | 2.4 秒 | 应用扩展 | (14, 28) |
| no-drop | 禁止放置 | [护住草莓](https://taekchef.github.io/snowberry/?outfit=lilac&clip=no-drop#actions) | 1241–1280 | 2.0 秒 | 应用扩展 | (14, 29) |
| picker | 吸取颜色 | [试试颜色](https://taekchef.github.io/snowberry/?outfit=berry&clip=picker#actions) | 1281–1324 | 2.2 秒 | 应用扩展 | (3, 42) |
| erase | 橡皮擦 | [擦掉痕迹](https://taekchef.github.io/snowberry/?outfit=daisy&clip=erase#actions) | 1325–1360 | 1.8 秒 | 应用扩展 | (3, 37) |

## 跟随反应

桌面程序和网页按鼠标行为挑选动作。方向分成八个扇区。水平和斜向动作按左右方向翻转，上下移动各有独立姿势。快跑急停会刹车，竖直急停会落地。慢拖时先伸爪、抱住草莓，拖远后才悬空。下表记录动作片段本身的时长，各平台可依输入速度、停留时间和当前手势提前切换。角色的移动不会改变系统点击位置。

| 片段 | 触发场景 | 动作 | 工程帧范围 | 时长 | 类型 |
| --- | --- | --- | --- | --- | --- |
| walk | 慢移 | [迈着小碎步](https://taekchef.github.io/snowberry/?outfit=sailor&clip=walk#actions) | 1361–1382 | 1.1 秒 | 循环 |
| run | 快移 | [迎风跑起来](https://taekchef.github.io/snowberry/?outfit=honey&clip=run#actions) | 1383–1396 | 0.7 秒 | 循环 |
| brake | 急停 | [刹住脚步](https://taekchef.github.io/snowberry/?outfit=lilac&clip=brake#actions) | 1397–1410 | 0.7 秒 | 单次 |
| joy | 轻点 | [送你一颗心](https://taekchef.github.io/snowberry/?outfit=berry&clip=joy#actions) | 1411–1432 | 1.1 秒 | 单次 |
| shy | 连点 | [捧脸害羞](https://taekchef.github.io/snowberry/?outfit=daisy&clip=shy#actions) | 1433–1464 | 1.6 秒 | 单次 |
| nap | 休息 | [安静打盹](https://taekchef.github.io/snowberry/?outfit=sailor&clip=nap#actions) | 1465–1536 | 3.6 秒 | 循环 |
| curious | 好奇 | [听到什么了](https://taekchef.github.io/snowberry/?outfit=honey&clip=curious#actions) | 1537–1584 | 2.4 秒 | 循环 |
| dance | 开心 | [踩着节拍跳舞](https://taekchef.github.io/snowberry/?outfit=lilac&clip=dance#actions) | 1585–1632 | 2.4 秒 | 循环 |
| inspect | 观察 | [看看雏菊](https://taekchef.github.io/snowberry/?outfit=berry&clip=inspect#actions) | 1633–1688 | 2.8 秒 | 循环 |
| sing | 唱歌 | [哼一首小曲](https://taekchef.github.io/snowberry/?outfit=daisy&clip=sing#actions) | 1689–1752 | 3.2 秒 | 循环 |
| rise | 上移 | [仰头踮脚](https://taekchef.github.io/snowberry/?outfit=sailor&clip=rise#actions) | 1753–1768 | 0.8 秒 | 循环 |
| dive | 下移 | [俯身探路](https://taekchef.github.io/snowberry/?outfit=honey&clip=dive#actions) | 1769–1784 | 0.8 秒 | 循环 |
| climb | 左上、右上 | [向上扑腾](https://taekchef.github.io/snowberry/?outfit=lilac&clip=climb#actions) | 1785–1800 | 0.8 秒 | 循环 |
| glide | 左下、右下 | [顺风滑翔](https://taekchef.github.io/snowberry/?outfit=berry&clip=glide#actions) | 1801–1816 | 0.8 秒 | 循环 |
| tug | 长拖 | [悬空踢腿](https://taekchef.github.io/snowberry/?outfit=daisy&clip=tug#actions) | 1817–1840 | 1.2 秒 | 循环 |
| land | 松手 | [弹一下站稳](https://taekchef.github.io/snowberry/?outfit=sailor&clip=land#actions) | 1841–1856 | 0.8 秒 | 单次 |

## 表情和日常

在「表情」分组可以单独点播。发抖、飞吻、星星眼和哈欠还能由鼠标手势触发。停下不动时，她会挑选不同的休息动作。每一段都有单独的起势和收势。桌面跟随的四个手势之间间隔 4 秒。

| 片段 | 表情 | 动作 | 工程帧范围 | 时长 | 试一试 |
| --- | --- | --- | --- | --- | --- |
| shiver | 发抖 | [冷得直哆嗦](https://taekchef.github.io/snowberry/?outfit=honey&clip=shiver#actions) | 1857–1904 | 2.4 秒 | 快速左右或上下晃两个来回 |
| sneeze | 喷嚏 | [啊嚏一声](https://taekchef.github.io/snowberry/?outfit=lilac&clip=sneeze#actions) | 1905–1944 | 2 秒 | 点播 |
| yawn | 哈欠 | [困得打哈欠](https://taekchef.github.io/snowberry/?outfit=berry&clip=yawn#actions) | 1945–1992 | 2.4 秒 | 从左上角写大写 Z |
| stretch | 懒腰 | [踮脚伸个懒腰](https://taekchef.github.io/snowberry/?outfit=daisy&clip=stretch#actions) | 1993–2040 | 2.4 秒 | 点播 |
| clap | 鼓掌 | [拍拍小爪子](https://taekchef.github.io/snowberry/?outfit=sailor&clip=clap#actions) | 2041–2080 | 2 秒 | 点播 |
| laugh | 大笑 | [笑得前仰后合](https://taekchef.github.io/snowberry/?outfit=honey&clip=laugh#actions) | 2081–2120 | 2 秒 | 点播 |
| surprise | 吃惊 | [吓得跳起来](https://taekchef.github.io/snowberry/?outfit=lilac&clip=surprise#actions) | 2121–2152 | 1.6 秒 | 点播 |
| idea | 灵感 | [想到好主意](https://taekchef.github.io/snowberry/?outfit=berry&clip=idea#actions) | 2153–2192 | 2 秒 | 点播 |
| cry | 掉泪 | [眼泪汪汪](https://taekchef.github.io/snowberry/?outfit=daisy&clip=cry#actions) | 2193–2240 | 2.4 秒 | 点播 |
| pout | 生气 | [气得跺跺脚](https://taekchef.github.io/snowberry/?outfit=sailor&clip=pout#actions) | 2241–2280 | 2 秒 | 点播 |
| sigh | 叹气 | [长长叹口气](https://taekchef.github.io/snowberry/?outfit=honey&clip=sigh#actions) | 2281–2320 | 2 秒 | 点播 |
| love | 飞吻 | [送出一颗心](https://taekchef.github.io/snowberry/?outfit=lilac&clip=love#actions) | 2321–2360 | 2 秒 | 一笔画爱心 |
| sparkle | 星星眼 | [双眼亮晶晶](https://taekchef.github.io/snowberry/?outfit=berry&clip=sparkle#actions) | 2361–2400 | 2 秒 | 一笔画圆 |
| sweep | 扫地 | [打扫小院子](https://taekchef.github.io/snowberry/?outfit=daisy&clip=sweep#actions) | 2401–2448 | 2.4 秒 | 点播 |
| water | 浇水 | [照顾小花苗](https://taekchef.github.io/snowberry/?outfit=sailor&clip=water#actions) | 2449–2496 | 2.4 秒 | 点播 |
| snack | 加餐 | [偷吃小草莓](https://taekchef.github.io/snowberry/?outfit=honey&clip=snack#actions) | 2497–2536 | 2 秒 | 点播 |

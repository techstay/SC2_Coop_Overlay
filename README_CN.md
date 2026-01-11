# StarCraft II 合作模式覆盖层 (SCO)

- [**点击此处下载**](https://github.com/FluffyMaguro/SC2_Coop_Overlay/releases/download/2.47/SC2CoopOverlay.2.47.zip)

- 或使用 Python 3.10+ 运行脚本：

```sh
# 同步依赖并运行
uv sync --no-dev
uv run python SCO.py
```

该应用显示一个覆盖层，包含《星际争霸 II》合作模式游戏的录像分析。它还提供比赛历史、基于录像的各种统计数据、指挥官随机器、游戏开始时显示的玩家信息、自定义 Twitch 机器人（可集成到 MM 地图中）等功能。

对于主播，可以将覆盖层添加到 Open Broadcaster Software (OBS) 或其他流媒体软件中作为另一个图层。它可以通过简单的编辑 HTML、CSS 和 JS 文件来自定义。

如需报告错误、反馈或建议，请访问 [我的 Discord](https://discord.com/invite/FtGdhqD)。

游戏结束后显示的信息：
![Screenshot](https://i.imgur.com/4fipWEZ.jpg)

![Screenshot](https://i.imgur.com/PTZ8Nwn.png)

游戏开始时显示的信息：
<img width="100%" alt="游戏开始时的覆盖层信息" src="https://i.imgur.com/1hrMteQ.png">

## 如何使用

1. 解压压缩包
2. 运行可执行文件 (SCO.exe)
3. 一些杀毒程序对打包的 Python 应用非常敏感。如果遇到问题，请在杀毒软件中为该应用所在的文件夹添加例外。
4. 使用应用中的热键或按钮来控制覆盖层。它也会在每局游戏后自动显示。
5. 在《星际争霸 II》中将显示模式设置为无边框全屏 (Windowed fullscreen)

要退出应用程序，右键点击系统托盘中的图标，然后点击"退出"。

![Screenshot](https://i.imgur.com/zq8DBy8.jpg)

## OBS 设置

如果您使用游戏捕获，必须手动将覆盖层添加到 OBS 中。

<img width="100%" alt="将布局文件拖动到 OBS" src="https://i.imgur.com/ECARj6M.png">

<img width="52.38%" alt="将布局适应屏幕" src="https://i.imgur.com/dNSWhq4.png">

## 截图

**设置界面：**

![Screenshot](https://i.imgur.com/FU6vL5y.png)

**设置界面（深色主题）：**

![Screenshot](https://i.imgur.com/m2RKl5U.png)

**最近玩过的游戏列表：**

![Screenshot](https://i.imgur.com/THvYdpf.png)

**一起玩过的玩家列表：**

![Screenshot](https://i.imgur.com/ndrOQ4A.png)

**地图统计：**

![Screenshot](https://i.imgur.com/eY2quJ6.png)

**您和盟友指挥官的统计数据：**

![Screenshot](https://i.imgur.com/YTts8u6.png)

**单位统计：**

![Screenshot](https://i.imgur.com/knFR51v.png)

**指挥官随机器：**

![Screenshot](https://i.imgur.com/4P4ga0L.png)

**Twitch 聊天覆盖层：**

![Screenshot](https://i.imgur.com/JLH9AJA.jpg)

**性能覆盖层：**

![Screenshot](https://i.imgur.com/Z9Ekvdx.jpg)
**以及更多...**

## 其他说明

- 该覆盖层针对 Windows 10 开发。在较旧版本的 Windows 上可能无法正常工作（覆盖层下方出现黑色背景）。
  在 Windows 7 上，启用 Aero 主题并在"窗口颜色"中设置"启用透明度"。
- 在 MacOS 或 Linux 上，在安装所需包后使用"`sudo python3 SCO.py`"运行脚本。它已在 MacOS 和 Linux 上成功测试，但每个发行版和操作系统版本都有其特殊性。
- 该应用程序仅在启动时连接互联网以检查新版本，或者如果您设置了自动录像上传，则填写了账户名和密码。
- 该应用程序与暴雪的服务条款不冲突。它使用暴雪官方库 (s2protocol) 来解析录像，以及《星际争霸 II》运行时提供的信息。
- 您可以编辑布局 .html 文件。通过 CSS (custom.css) 更改其样式或通过 javascript (custom.js) 更改其他功能。
- 间接被击毁的拦截机会计入玩家的击杀数，这与游戏中显示的击杀数不同。直接被击毁的拦截机在两种情况下都会被计数。

## 覆盖层自定义

要进行自定义，请在覆盖层文件夹（在 Layouts/ 中）中找到 **custom.css** 和 **custom.js**。
这些文件包含您的自定义内容，并且在覆盖层更新时不会被覆盖。

**1. 更改显示的单位数量**

将此添加到 _custom.js_ 中并更改该值。较高的数字可能会与其他元素重叠或不适合屏幕。

```javascript
maxUnits = 5;
```

**2. 隐藏单位下方的条形**

将此添加到 _custom.css_

```css
.unitkillbg {
  opacity: 0;
}
```

**3. 隐藏某些图表**

将此添加到 _custom.js_ 中，并删除您不需要的图表。

```javascript
CC = {
  army: null,
  supply: null,
  killed: null,
  mining: null,
};
```

**4. 当新的录像数据填充时运行的自定义函数**

将类似的内容添加到 custom.js 中。该函数将在添加新数据时运行。

```javascript
function func_on_new_data(data) {
  // 这将显示录像数据的结构（可以删除）
  for (var key in data) {
    console.log(key + ":\t\t" + data[key] + "\t\t");
  }
}
```

此示例显示奖励完成时间而不是仅显示数字。

```javascript
function func_on_new_data(data) {
  setTimeout(() => {
    document.getElementById("map").innerHTML = `${
      data["map_name"]
    }&nbsp;&nbsp;(${format_length(data["length"])})`;
    document.getElementById(
      "brutal"
    ).innerHTML += `<br><span style="color: #FFE670">${data["bonus"].join(
      "|"
    )}</span>`;
  }, 1);
}
```

## 更新日志

[发布版本和更新日志](https://github.com/FluffyMaguro/SC2_Coop_Overlay/releases)

## 配置文件

**Twitch 机器人**可以按此方式设置。
_bot_oauth_ 必须由 Twitch 生成，例如[在这里](https://twitchapps.com/tmi/)。也可以在配置文件中更改问候语、禁用的单位和突变因子，以及对用户命令的响应。

```
  "twitchbot": {
    "channel_name": "fluffymaguro",
    "bot_name": "veryfluffybot",
    "bot_oauth": "oauth:r8b5...............",
    "bank_locations": {
      "Default": "C:/Users/Maguro/Documents/StarCraft II/Accounts/114803619/1-S2-1-4189373/Banks/1-S2-1-4189373/MMTwitchIntegration.SC2Bank",
      "Local": "C:/Users/Maguro/Documents/StarCraft II/Banks/MMTwitchIntegration.SC2Bank",
      "EU": "C:/Users/Maguro/Documents/StarCraft II/Accounts/452875987/2-S2-1-7503439/Banks/2-S2-1-1174830/MMTwitchIntegration.SC2Bank"
      },

      ...

   }
```

您可以更改**距显示器右侧的偏移量**。
负值表示更向左。

```
"right_offset": 0,
```

您可以通过相对缩放因子更改**字体大小**。默认值为 1。

```
"font_scale": 1,
```

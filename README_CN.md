# Cinnamon Seasonal Wallpaper

[English](README.md) | 简体中文

Linux Mint / Cinnamon 动态壁纸扩展。基于 [cinnamon-dynamic-wallpaper](https://github.com/TobiZog/cinnamon-dynamic-wallpaper)，在原有「一天 10 个时段」切换之上，增加春、夏、秋、冬四套独立壁纸。

一天之内仍按日出日落（或自定义时段）换图；跨过季节分界后，整套图源会切到对应季节。

## 功能

- 春 / 夏 / 秋 / 冬各自一套壁纸
- 季节历法：气象学（3/1、6/1、9/1、12/1）、天文学（3/20、6/21、9/22、12/21）、自定义 MM-DD
- 北半球 / 南半球 / 按纬度自动判断
- 每个季节可选内置图集、HEIC 文件或自定义文件夹；HEIC / 文件夹可为每个时段单独选图
- 保留原扩展的 10 个日间时段、网络定位、自定义经纬度、HEIC 导入、登录屏壁纸、动态渐变背景
- 若本机已安装原版 `cinnamon-dynamic-wallpaper@TobiZog`，会自动复用它的 12 套内置图（aurora、island、lakeside 等）
- 自带每季 9 张占位图，不依赖原版图集也能立刻跑起来

## 安装

```bash
git clone https://github.com/LightPolarisCN/cinnamon-seasonal-wallpaper.git
cd cinnamon-seasonal-wallpaper
./install.sh
```

或手动复制：

```bash
cp -r cinnamon-seasonal-wallpaper@polaris ~/.local/share/cinnamon/extensions/
```

然后：

1. 打开「系统设置 → 扩展」
2. 启用 **Cinnamon Seasonal Wallpaper**
3. 点齿轮打开配置窗口
4. 在 **壁纸** 页为春夏秋冬各选一套图（内置图集、HEIC 或自定义文件夹），点「应用 / 确定」
5. HEIC / 自定义文件夹会显示 10 个时段下拉框，可为每个时段单独选图
6. 关掉「启用四季壁纸」后，同一页恢复原来的全年图集 / HEIC / 源文件夹

依赖：Python 3、GTK 3、PyGObject、Pillow。HEIC 导入需要 ImageMagick。界面已带简体中文，跟随系统语言显示。

## 季节怎么判定

默认气象学、北半球：

| 季节 | 起始 |
| --- | --- |
| 春 | 3 月 1 日 |
| 夏 | 6 月 1 日 |
| 秋 | 9 月 1 日 |
| 冬 | 12 月 1 日 |

南半球会把春/秋、夏/冬对调。Hemisphere 选 `auto` 时，用定位页的纬度判断（纬度 < 0 视为南半球）。

每个季节的图源：

1. 选 **Image Set**：优先用本扩展或原版 CDW 的同名图集
2. 选 **HEIC file**：导入 HEIC，解压到该季节自己的目录，再为 10 个时段选图
3. 选 **Source Folder**：用该文件夹里的 jpg/png，同样可为每个时段单独选图
4. 都找不到时，回退到 `res/images/seasons/<季节>/` 占位图

文件夹里的文件名如果是 `1.jpg` … `9.jpg`，会沿用原扩展的时段映射（夜=9，黎明=1，…）。否则按文件名排序，循环填满 10 个时段。

## 调试

配置窗口：

```bash
python3 ~/.local/share/cinnamon/extensions/cinnamon-seasonal-wallpaper@polaris/5.4/src/main.py
```

只刷新一次壁纸：

```bash
python3 ~/.local/share/cinnamon/extensions/cinnamon-seasonal-wallpaper@polaris/5.4/src/main.py loop
```

日志可看 Melange（Super + L）。

## 和原扩展的关系

架构、日间时段算法、Glade 配置窗口都沿用 TobiZog 的实现（GPL-3.0）。本扩展使用独立 UUID，可与原扩展并存；不要同时启用两个，否则会抢桌面壁纸。

## 许可证

GPL-3.0。原项目版权归 Tobias / TobiZog。

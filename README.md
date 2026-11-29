# REM-Robot_Embodiment_World

[浏览在线图鉴](https://chenxuh-autobot.github.io/REM-Robot_Embodiment_World/)

追求小而精，涵盖具身智能业界和学界常见本体硬件，包含发布时间、本体参数、型号、开发接口、仿真资产和实机数据。

个人整理资料，仅供学习参考使用。

## 本地查看

    python3 scripts/build.py
    python3 -m http.server 8000 --directory docs

打开 http://127.0.0.1:8000/。站点无需安装依赖。修改 [原始数据](data/README.md) 后重新生成页面。用 python3 scripts/build.py --check 检查已提交的静态页面与数据是否一致。

## 发布

GitHub Pages 直接从 main 分支的 docs 目录发布。每个型号都有独立的静态详情地址。图片作者、源文件和许可在站内「资料口径」页列出。

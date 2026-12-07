# 备份压缩包恢复

此目录保留了原始压缩包的二进制分卷。下载或克隆本仓库后，在仓库目录运行下面的命令。脚本会把分卷拼接到原文件相对路径，并校验 SHA-256。需要 Python 3.11 或更新版本。

    python backup-archives/restore.py

archives.json 记录了每个原始压缩包的路径、大小和校验值。

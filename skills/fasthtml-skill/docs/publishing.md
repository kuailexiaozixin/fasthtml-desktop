# 发布到 GitHub（维护者程序）

本技能的本地布局与 GitHub 发布布局不同，**不要改动本地文件结构来迁就发布**：

- 本地：技能根目录直接是 `SKILL.md` + `references/` + `scripts/` + `templates/` 等，
  本地**不存在** `skills/` 目录（根目录是唯一源码位置）。
- 远端仓库：必须是 `skills/fasthtml-skill/SKILL.md` 结构。发布必须用 `gh skill publish`
  建 release；只 `git push` 不跑 publish 缺少规范校验与 release，只跑 publish 不 push
  会得到 tag 指向旧提交的假绿。**固定顺序：同步到发布工作树 → 提交 → push → dry-run → publish → 回查远端。**

## 发布步骤

```bash
# 0. 确认远端默认分支（不要假定为 main）
BRANCH=$(gh api repos/kuailexiaozixin/fasthtml-skill --jq .default_branch)

# 1. 用 git worktree 从远端默认分支建独立发布工作树（不碰本地工作树）
git -C <本地技能仓库> worktree add --detach <临时发布目录> "origin/$BRANCH"

# 2. 同步本地内容到 <发布目录>/skills/fasthtml-skill/
#    - 整树替换该目录：复制本地根下全部文件，排除 .git、.venv、__pycache__、
#      manifest.json.lock 与 examples/ 上游快照目录（examples/ 只保留 README.md 与 check_deps.py）
#    - 仓库根元文件（README.md、package.json、.github/ 等发布根那份）保持远端原样
#    - 内容未变、仅行尾（CRLF/LF）或 BOM/末尾换行有差异的文件，还原为远端版本，避免伪 diff

# 3. 提交并推送到远端默认分支（publish 只打 tag + 建 release，不推代码）
git -C <发布目录> add -A
git -C <发布目录> commit -m "<技能名> vX.Y.Z — <本次改动摘要>"
git -C <发布目录> push origin "HEAD:$BRANCH"

# 4. 发布前校验（warning 可接受，error 必须修）
gh skill publish --dry-run <发布目录>

# 5. 正式发布（--tag 指定下一版本号；确认无既存同名 tag 后顺延）
#    gh 不在 PATH 时用绝对路径；交互提问用管道喂答案；网络通路按当场探测选择
printf 'n\n' | gh skill publish --tag vX.Y.Z <发布目录>

# 6. 回查远端，不能只看退出码
#    - 远端默认分支 tree sha 必须等于发布工作树 HEAD 的 tree sha
#    - 抽查本次新增/删除的文件在远端确实存在/不存在
#    - 核对 release 说明里 Full Changelog 的对比基线是不是上一版本

# 7. 清理发布工作树
git -C <本地技能仓库> worktree remove <临时发布目录>
```

## 发布前检查清单

- [ ] 发布树里只有 `skills/fasthtml-skill/` 一处技能副本，本地无 `skills/` 目录。
- [ ] 同步差异已剔除行尾/BOM 噪声；发布前扫一遍硬编码密钥。
- [ ] 最新 release 版本已确认，新 tag 为下一顺延版本号。
- [ ] `package.json` 版本与本次 tag 对应（`publish.yml` 会在打 tag 时自动跑 npm 发布，版本号没改会因重复发布失败；失败不影响 GitHub release，但应避免）。
- [ ] 发布后远端 tree sha 核对通过，工作树已删除。

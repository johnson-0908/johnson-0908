<p align="center">
  <a href="https://johnson-0908.github.io" title="Visit personal homepage">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark.svg" />
      <source media="(prefers-color-scheme: light)" srcset="./assets/hero-light.svg" />
      <img alt="Johnson Jiang — Full-Stack & AI Engineer" src="./assets/hero-dark.svg" width="100%" />
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://johnson-0908.github.io"><b>Homepage</b> · 个人主页</a>
  &nbsp;&nbsp;&nbsp;·&nbsp;&nbsp;&nbsp;
  <a href="https://github.com/johnson-0908?tab=repositories"><b>Repositories</b> · 仓库</a>
  &nbsp;&nbsp;&nbsp;·&nbsp;&nbsp;&nbsp;
  <a href="mailto:johnson@eoait.com"><b>Email</b> · johnson@eoait.com</a>
  &nbsp;&nbsp;&nbsp;·&nbsp;&nbsp;&nbsp;
  <sub>Shenzhen, China (UTC+8)</sub>
</p>

<br />

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/metrics-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/metrics-light.svg" />
    <img alt="GitHub Metrics Snapshot" src="./assets/metrics-dark.svg" width="100%" />
  </picture>
</p>

### Selected Work · 代表项目

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://github.com/johnson-0908/refund-workbench"><b>refund-workbench</b></a>
      &nbsp;<sup><code>Full-Stack</code></sup>
      <br /><br />
      Enterprise financial refund workbench focused on idempotency, state consistency, tenant/role isolation, and digest-pinned Docker delivery.<br />
      <sub>面向企业财务操作的退款工作台，关注幂等、状态一致性、租户权限隔离与一键容器化可复现部署。</sub>
      <br /><br />
      <code>Go</code> <code>Vue 3</code> <code>TypeScript</code> <code>MySQL</code> <code>Redis</code> <code>Kafka</code> <code>Docker</code>
    </td>
    <td width="50%" valign="top">
      <a href="https://github.com/johnson-0908/otp_penal"><b>ops-panel</b></a>
      &nbsp;<sup><code>3 Releases</code></sup>
      <br /><br />
      Lightweight, security-first custom operations panel designed to pair with 1Panel, with TOTP 2FA and enforced first-run password rotation.<br />
      <sub>配合 1Panel 使用的轻量安全运维面板，内置 TOTP 双因素认证与首次强制改密机制。</sub>
      <br /><br />
      <code>Go</code> <code>TypeScript</code> <code>TOTP 2FA</code> <code>1Panel</code> <code>Shell</code>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://github.com/johnson-0908/vibe-coding-guide"><b>vibe-coding-guide</b></a>
      &nbsp;<sup><code>Handbook</code></sup>
      <br /><br />
      Practical full-stack engineering guide for AI-assisted development — emphasizing technical judgment, architecture, and acceptance criteria.<br />
      <sub>面向 AI Coding / 独立开发者的全栈工程指南：聚焦技术判断力、边界意识与 AI 协作验收标准。</sub>
      <br /><br />
      <code>AI Coding</code> <code>Architecture</code> <code>Workflow</code> <code>Engineering</code>
    </td>
    <td width="50%" valign="top">
      <a href="https://github.com/johnson-0908/PCL-Panda"><b>PCL-Panda</b></a>
      &nbsp;<sup><code>Desktop</code></sup>
      <br /><br />
      Source-available third-party derivative of PCL2 Minecraft launcher with isolated config scope, Modrinth integration, and clean provenance.<br />
      <sub>基于 PCL 公开源码独立修改的桌面启动器，独立配置隔离、集成 Modrinth 与 GitHub Actions 发布链路。</sub>
      <br /><br />
      <code>VB.NET</code> <code>C#</code> <code>WPF</code> <code>GitHub Actions</code>
    </td>
  </tr>
</table>

<details>
  <summary><sub><b>Release &amp; OTA Distribution Channels · 客户端更新发布通道（4 repos · 41 releases）</b></sub></summary>
  <br />
  <table>
    <thead>
      <tr>
        <th align="left">Repository</th>
        <th align="left">Purpose</th>
        <th align="right">Releases</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><a href="https://github.com/johnson-0908/panda-scan-update"><code>panda-scan-update</code></a></td>
        <td>OTA auto-update manifest &amp; Windows installer releases (熊猫记件助手)</td>
        <td align="right">17</td>
      </tr>
      <tr>
        <td><a href="https://github.com/johnson-0908/panda-matrix-update"><code>panda-matrix-update</code></a></td>
        <td>Cross-platform client update manifests (Win / macOS) &amp; release assets</td>
        <td align="right">15</td>
      </tr>
      <tr>
        <td><a href="https://github.com/johnson-0908/video_face_check"><code>video_face_check</code></a></td>
        <td>FaceCheck client OTA update assets via GitHub Releases</td>
        <td align="right">8</td>
      </tr>
      <tr>
        <td><a href="https://github.com/johnson-0908/prompt-draw-update"><code>prompt-draw-update</code></a></td>
        <td>Desktop AI client installers, manifests &amp; delta packages (天豆AI)</td>
        <td align="right">1</td>
      </tr>
    </tbody>
  </table>
</details>

<br />

### Technical Stack · 技术栈

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/stack-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/stack-light.svg" />
    <img alt="Technical Stack Matrix" src="./assets/stack-dark.svg" width="100%" />
  </picture>
</p>

### How I Work · 工程习惯

- **Boundaries before code** — Define state transitions, failure modes, and acceptance checklists before asking tools or teammates to implement.
- **Deterministic delivery** — Pinned versions, reproducible Docker builds, scripted startup, and automated GitHub Releases / OTA manifests.
- **Pragmatic AI tooling** — Use LLMs to accelerate full-stack iteration while keeping security defaults, review rigor, and architecture under human ownership.

<br />

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/footer-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/footer-light.svg" />
    <img alt="Footer" src="./assets/footer-dark.svg" width="100%" />
  </picture>
</p>

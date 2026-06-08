/** 几何头像 —— 纯 SVG 渲染，替代 emoji */

interface Props {
  role: "user" | "assistant";
  size?: number;
}

export function Avatar({ role, size = 28 }: Props) {
  if (role === "user") {
    // 用户：圆角方形 + 铜色渐变 + 人物剪影
    return (
      <svg width={size} height={size} viewBox="0 0 28 28" fill="none" className="shrink-0">
        <rect width="28" height="28" rx="6" fill="url(#uGrad)" />
        <defs>
          <linearGradient id="uGrad" x1="0" y1="0" x2="28" y2="28">
            <stop stopColor="#c9863e" />
            <stop offset="1" stopColor="#a0682a" />
          </linearGradient>
        </defs>
        <circle cx="14" cy="10" r="4" fill="rgba(255,255,255,0.85)" />
        <path
          d="M6 24c0-4.4 3.6-8 8-8s8 3.6 8 8"
          stroke="rgba(255,255,255,0.6)"
          strokeWidth="2"
          fill="none"
        />
      </svg>
    );
  }

  // AI 助手：六边形 + 金色渐变 + 节点网络图案
  return (
    <svg width={size} height={size} viewBox="0 0 28 28" fill="none" className="shrink-0">
      <rect width="28" height="28" rx="6" fill="url(#aiGrad)" />
      <defs>
        <linearGradient id="aiGrad" x1="0" y1="0" x2="28" y2="28">
          <stop stopColor="#e6b450" />
          <stop offset="1" stopColor="#c9863e" />
        </linearGradient>
      </defs>
      {/* 节点 */}
      <circle cx="14" cy="8" r="2" fill="rgba(255,255,255,0.9)" />
      <circle cx="8" cy="14" r="1.8" fill="rgba(255,255,255,0.7)" />
      <circle cx="20" cy="14" r="1.8" fill="rgba(255,255,255,0.7)" />
      <circle cx="10.5" cy="20" r="1.5" fill="rgba(255,255,255,0.5)" />
      <circle cx="17.5" cy="20" r="1.5" fill="rgba(255,255,255,0.5)" />
      {/* 连线 */}
      <line x1="14" y1="10" x2="10" y2="13" stroke="rgba(255,255,255,0.3)" strokeWidth="0.8" />
      <line x1="14" y1="10" x2="18" y2="13" stroke="rgba(255,255,255,0.3)" strokeWidth="0.8" />
      <line x1="8" y1="15" x2="10" y2="19" stroke="rgba(255,255,255,0.2)" strokeWidth="0.8" />
      <line x1="20" y1="15" x2="18" y2="19" stroke="rgba(255,255,255,0.2)" strokeWidth="0.8" />
      {/* 中心亮点 */}
      <circle cx="14" cy="8" r="3.5" fill="rgba(255,255,255,0.15)" />
    </svg>
  );
}

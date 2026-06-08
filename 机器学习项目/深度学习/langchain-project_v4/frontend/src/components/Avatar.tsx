interface Props { role: 'user' | 'assistant'; size?: number }

export function Avatar({ role, size = 32 }: Props) {
  const isUser = role === 'user';
  return (
    <div
      className="shrink-0 rounded-full flex items-center justify-center"
      style={{ width: size, height: size }}
    >
      <svg width={size} height={size} viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
        {/* 渐变背景 */}
        <defs>
          <linearGradient id={`avatar-${role}`} x1="0" y1="0" x2="1" y2="1">
            {isUser ? (
              <>
                <stop offset="0%" stopColor="#6366f1" />
                <stop offset="100%" stopColor="#a855f7" />
              </>
            ) : (
              <>
                <stop offset="0%" stopColor="#8b5cf6" />
                <stop offset="100%" stopColor="#6366f1" />
              </>
            )}
          </linearGradient>
        </defs>
        {/* 圆形底 */}
        <circle cx="20" cy="20" r="20" fill={`url(#avatar-${role})`} opacity="0.15" />
        <circle cx="20" cy="20" r="18" fill={`url(#avatar-${role})`} />

        {isUser ? (
          /* 用户：人物轮廓 */
          <>
            <circle cx="20" cy="15" r="6" fill="white" opacity="0.95" />
            <ellipse cx="20" cy="32" rx="10" ry="8" fill="white" opacity="0.95" />
          </>
        ) : (
          /* AI：四角星 + 中心圆 */
          <>
            <path d="M20 6 L22.5 16 L32 16 L24 21.5 L27 31 L20 25.5 L13 31 L16 21.5 L8 16 L17.5 16 Z"
                  fill="white" opacity="0.9" />
            <circle cx="20" cy="20" r="3" fill={`url(#avatar-${role})`} />
          </>
        )}
      </svg>
    </div>
  );
}

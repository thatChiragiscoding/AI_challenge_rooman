/**
 * StatusBadge.jsx — Displays a lead's classification or status as a colored pill badge.
 */
export default function StatusBadge({ classification, size = 'sm' }) {
  if (!classification) {
    return <span className={`badge badge-unqualified`}>Unqualified</span>;
  }

  const classMap = {
    HOT: 'badge-hot',
    WARM: 'badge-warm',
    COLD: 'badge-cold',
  };

  const emojiMap = {
    HOT: '🔥',
    WARM: '🌤️',
    COLD: '❄️',
  };

  return (
    <span className={`badge ${classMap[classification] || 'badge-unqualified'}`}>
      {emojiMap[classification]} {classification}
    </span>
  );
}

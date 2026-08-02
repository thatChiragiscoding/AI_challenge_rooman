/**
 * ScoreGauge.jsx — Circular SVG gauge showing lead score visually.
 */
export default function ScoreGauge({ score, maxScore = 130, classification }) {
  const radius = 52;
  const circumference = 2 * Math.PI * radius;
  const percentage = Math.min(score / maxScore, 1);
  const offset = circumference - percentage * circumference;

  const strokeColor =
    classification === 'HOT' ? '#EF4444' :
    classification === 'WARM' ? '#F59E0B' :
    classification === 'COLD' ? '#6366F1' : '#5B8DEF';

  return (
    <div className="score-gauge">
      <div className="score-circle">
        <svg width="120" height="120" viewBox="0 0 120 120">
          <circle className="score-circle-bg" cx="60" cy="60" r={radius} />
          <circle
            className="score-circle-fill"
            cx="60" cy="60" r={radius}
            stroke={strokeColor}
            strokeDasharray={circumference}
            strokeDashoffset={offset}
          />
        </svg>
        <div className="score-number">
          <div className="score-value">{score}</div>
          <div className="score-max">/ {maxScore}</div>
        </div>
      </div>
    </div>
  );
}

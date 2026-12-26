// Normalized, per-frame inputs only. No labels, targets, flags or counts.
export const channels=['elbow','span','knee','ankleOffset','legVisible'];
export function features(angle,span,knee,leg,pts){
  const ok=Number.isFinite(knee)&&leg;
  const side=ok?leg.side:0;
  return [(angle-130)/50,(span-.35)*4,ok?(knee-155)/30:0,
    ok?(pts[25+side].y-pts[27+side].y)*10:0,ok?1:0];
}

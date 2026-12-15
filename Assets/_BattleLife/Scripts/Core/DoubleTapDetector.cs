namespace BattleLife.Core
{
    /// <summary>Detects two presses of the same key within <see cref="Window"/> seconds.</summary>
    public sealed class DoubleTapDetector
    {
        public float Window { get; }
        float _lastPress = float.NegativeInfinity;

        public DoubleTapDetector(float window = 0.25f) => Window = window;

        /// Call on every key-down. Returns true when this press completes a double tap.
        public bool Press(float time)
        {
            bool isDouble = time - _lastPress <= Window;
            // A completed double tap is consumed so a third quick press does not trigger again.
            _lastPress = isDouble ? float.NegativeInfinity : time;
            return isDouble;
        }
    }

    /// <summary>Simple time-based cooldown.</summary>
    public sealed class Cooldown
    {
        public float Duration { get; set; }
        float _readyAt = float.NegativeInfinity;

        public Cooldown(float duration) => Duration = duration;
        public bool IsReady(float time) => time >= _readyAt;
        public float Remaining(float time) => _readyAt > time ? _readyAt - time : 0f;
        public void Trigger(float time) => _readyAt = time + Duration;
    }
}

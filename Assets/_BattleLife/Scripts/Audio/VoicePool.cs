using System.Collections.Generic;

namespace BattleLife.Audio
{
    /// <summary>Who may use which of N pooled audio sources. Pure bookkeeping (EditMode tested): a global cap
    /// (the pool size) plus a cap per voice group, so a horde can't drown out the gunfire. When full, the
    /// oldest voice of the same or lower priority is stolen; otherwise the new sound is dropped.</summary>
    public sealed class VoicePool
    {
        struct Slot { public bool busy; public string group; public float start, end; public int priority; }

        readonly Slot[] _slots;
        readonly Dictionary<string, int> _caps;
        public int Capacity => _slots.Length;
        public int DefaultGroupCap { get; set; }

        public static readonly Dictionary<string, int> DefaultCaps = new()
        {
            { "gunfire", 14 }, { "guntail", 6 }, { "foley", 6 }, { "impact", 12 }, { "steps", 10 },
            { "zombievoice", 6 }, { "zombie", 6 }, { "player", 6 }, { "ui", 6 }, { "misc", 8 },
        };

        public VoicePool(int capacity, Dictionary<string, int> caps = null, int defaultGroupCap = 8)
        {
            _slots = new Slot[capacity];
            _caps = caps ?? DefaultCaps;
            DefaultGroupCap = defaultGroupCap;
        }

        public int CapFor(string group) => group != null && _caps.TryGetValue(group, out var c) ? c : DefaultGroupCap;

        public int ActiveCount(float now) { Expire(now); int n = 0; foreach (var s in _slots) if (s.busy) n++; return n; }

        public int ActiveCount(string group, float now)
        {
            Expire(now);
            int n = 0;
            foreach (var s in _slots) if (s.busy && s.group == group) n++;
            return n;
        }

        /// A slot index to play on, or -1 when the sound should be dropped.
        public int Acquire(string group, int priority, float now, float duration)
        {
            Expire(now);
            int index = -1;
            if (ActiveCountNoExpire(group) >= CapFor(group))
                index = Oldest(s => s.group == group && s.priority <= priority);
            else
            {
                for (int i = 0; i < _slots.Length; i++) if (!_slots[i].busy) { index = i; break; }
                if (index < 0) index = Oldest(s => s.priority <= priority);
            }
            if (index < 0) return -1;
            _slots[index] = new Slot { busy = true, group = group, start = now, end = now + duration, priority = priority };
            return index;
        }

        /// Loops and voices that end early give their slot back.
        public void Release(int index)
        {
            if (index >= 0 && index < _slots.Length) _slots[index].busy = false;
        }

        public bool IsBusy(int index, float now) { Expire(now); return _slots[index].busy; }

        int ActiveCountNoExpire(string group)
        {
            int n = 0;
            foreach (var s in _slots) if (s.busy && s.group == group) n++;
            return n;
        }

        int Oldest(System.Func<Slot, bool> ok)
        {
            int best = -1; float t = float.MaxValue;
            for (int i = 0; i < _slots.Length; i++)
                if (_slots[i].busy && ok(_slots[i]) && _slots[i].start < t) { t = _slots[i].start; best = i; }
            return best;
        }

        void Expire(float now)
        {
            for (int i = 0; i < _slots.Length; i++)
                if (_slots[i].busy && now >= _slots[i].end) _slots[i].busy = false;
        }
    }

    /// <summary>Random variation without playing the same one twice in a row.</summary>
    public sealed class VariationPicker
    {
        readonly System.Random _rng;
        readonly Dictionary<string, int> _last = new();
        public VariationPicker(int seed) => _rng = new System.Random(seed);

        public int Next(string key, int count)
        {
            if (count <= 1) return 0;
            if (!_last.TryGetValue(key, out int last)) { int first = _rng.Next(count); _last[key] = first; return first; }
            int i = _rng.Next(count - 1);
            if (i >= last) i++;          // skip the last one
            _last[key] = i;
            return i;
        }

        /// Uniform in [-1, 1].
        public float Signed() => (float)(_rng.NextDouble() * 2.0 - 1.0);
    }
}

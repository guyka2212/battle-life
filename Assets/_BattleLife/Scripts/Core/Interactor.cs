using UnityEngine;

namespace BattleLife.Core
{
    public interface IInteractable
    {
        string Prompt { get; }
        bool CanInteract(GameObject who);
        void Interact(GameObject who);
    }

    /// <summary>E to interact with the nearest interactable in front of the player (loot crates, shop stations...).</summary>
    public class Interactor : MonoBehaviour
    {
        public float range = 2.6f;
        public IInteractable Current { get; private set; }
        static readonly Collider[] Buffer = new Collider[16];

        void Update()
        {
            Current = null;
            if (GameInput.UiOpen) return;
            int n = Physics.OverlapSphereNonAlloc(transform.position + Vector3.up, range, Buffer, ~0, QueryTriggerInteraction.Collide);
            float best = float.MaxValue;
            for (int i = 0; i < n; i++)
            {
                var it = Buffer[i].GetComponentInParent<IInteractable>();
                if (it == null || !it.CanInteract(gameObject)) continue;
                float d = (Buffer[i].transform.position - transform.position).sqrMagnitude;
                if (d < best) { best = d; Current = it; }
            }
            if (Current != null && GameInput.Interact.WasPressedThisFrame()) Current.Interact(gameObject);
        }
    }
}

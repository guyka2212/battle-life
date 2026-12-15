using UnityEngine;
using UnityEngine.InputSystem;

namespace BattleLife.Core
{
    /// <summary>All Battle Life key bindings, built in code so every scene gets them with no asset wiring.
    /// (A rebinding screen can later save overrides with InputActionRebindingExtensions.)</summary>
    public static class GameInput
    {
        public static readonly InputAction Move = new("Move", InputActionType.Value);
        public static readonly InputAction Look = new("Look", InputActionType.Value, "<Mouse>/delta");
        public static readonly InputAction Fire = new("Fire", InputActionType.Button, "<Mouse>/leftButton");
        public static readonly InputAction Aim = new("Aim", InputActionType.Button, "<Mouse>/rightButton");
        public static readonly InputAction Jump = new("Jump", InputActionType.Button, "<Keyboard>/space");
        public static readonly InputAction Sprint = new("Sprint", InputActionType.Button, "<Keyboard>/leftShift");   // double = teleport
        public static readonly InputAction Sneak = new("Sneak", InputActionType.Button, "<Keyboard>/leftCtrl");      // double = roll
        public static readonly InputAction Reload = new("Reload", InputActionType.Button, "<Keyboard>/r");
        public static readonly InputAction Inventory = new("Inventory", InputActionType.Button, "<Keyboard>/tab");
        public static readonly InputAction Upgrade = new("Upgrade", InputActionType.Button, "<Keyboard>/g");
        public static readonly InputAction Map = new("Map", InputActionType.Button, "<Keyboard>/m");
        public static readonly InputAction Menu = new("Menu", InputActionType.Button, "<Keyboard>/escape");
        public static readonly InputAction Screenshot = new("Screenshot", InputActionType.Button, "<Keyboard>/f2");
        public static readonly InputAction DebugData = new("DebugData", InputActionType.Button, "<Keyboard>/f3");
        public static readonly InputAction CameraView = new("CameraView", InputActionType.Button, "<Keyboard>/f5");
        public static readonly InputAction Interact = new("Interact", InputActionType.Button, "<Keyboard>/e");
        public static readonly InputAction Grenade = new("Grenade", InputActionType.Button, "<Keyboard>/q");
        public static readonly InputAction Melee = new("Melee", InputActionType.Button, "<Keyboard>/v");
        public static readonly InputAction Ping = new("Ping", InputActionType.Button, "<Keyboard>/b");
        public static readonly InputAction Chat = new("Chat", InputActionType.Button, "<Keyboard>/t");
        public static readonly InputAction Weapon1 = new("Weapon1", InputActionType.Button, "<Keyboard>/1");
        public static readonly InputAction Weapon2 = new("Weapon2", InputActionType.Button, "<Keyboard>/2");
        public static readonly InputAction Weapon3 = new("Weapon3", InputActionType.Button, "<Keyboard>/3");
        public static readonly InputAction Scroll = new("Scroll", InputActionType.Value, "<Mouse>/scroll/y");

        static bool _enabled;

        /// True while a menu (pause, shop, inventory...) has the cursor; gameplay ignores input then.
        public static bool UiOpen { get; set; }

        static GameInput()
        {
            Move.AddCompositeBinding("2DVector")
                .With("Up", "<Keyboard>/w").With("Down", "<Keyboard>/s")
                .With("Left", "<Keyboard>/a").With("Right", "<Keyboard>/d");
            Sprint.AddBinding("<Keyboard>/rightShift");
            Sneak.AddBinding("<Keyboard>/rightCtrl");
        }

        public static void Enable()
        {
            if (_enabled) return;
            foreach (var a in All) a.Enable();
            _enabled = true;
        }

        public static InputAction[] All => new[]
        {
            Move, Look, Fire, Aim, Jump, Sprint, Sneak, Reload, Inventory, Upgrade, Map, Menu, Screenshot,
            DebugData, CameraView, Interact, Grenade, Melee, Ping, Chat, Weapon1, Weapon2, Weapon3, Scroll
        };

        public static void SetCursorLocked(bool locked)
        {
            Cursor.lockState = locked ? CursorLockMode.Locked : CursorLockMode.None;
            Cursor.visible = !locked;
        }
    }
}

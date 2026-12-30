using DG.Tweening;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace PuzzleParty.UI.Kit
{
    /// <summary>
    /// Press feedback for kit buttons (design/art/STYLE.md, "States"). While held, the button's
    /// face sinks into its edge: every direct child (body, label, icons) moves down by
    /// <see cref="sinkDistance"/> and the button squashes slightly. The Button's sprite swap
    /// shows the pressed and grey sprites; this also gives labels the grey shadow when the button
    /// is disabled. Ignores presses while the Button is not interactable.
    /// </summary>
    [RequireComponent(typeof(Button))]
    public class KitButtonPress : MonoBehaviour, IPointerDownHandler, IPointerUpHandler,
        IPointerEnterHandler, IPointerExitHandler
    {
        [SerializeField] private float pressedScale = 0.97f;
        [SerializeField] private float sinkDistance;
        [SerializeField] private float pressDuration = 0.06f;
        [SerializeField] private float releaseDuration = 0.18f;
        [Tooltip("Label material while disabled (grey shadow); labels in its font swap to it.")]
        [SerializeField] private Material disabledLabelMaterial;

        private Button button;
        private Vector3 baseScale = Vector3.one;
        private RectTransform[] parts;
        private Vector2[] restPositions;
        private TMP_Text[] labels;
        private Material[] labelMaterials;
        private bool held, sunk, shownDisabled;

        void Awake()
        {
            button = GetComponent<Button>();
            baseScale = transform.localScale;

            if (disabledLabelMaterial != null)
            {
                // Labels in the disabled material's font (same atlas) get the grey shadow.
                var list = new System.Collections.Generic.List<TMP_Text>();
                foreach (var t in GetComponentsInChildren<TMP_Text>(true))
                    if (t.fontSharedMaterial != null &&
                        t.fontSharedMaterial.mainTexture == disabledLabelMaterial.mainTexture) list.Add(t);
                labels = list.ToArray();
                labelMaterials = new Material[labels.Length];
                for (int i = 0; i < labels.Length; i++) labelMaterials[i] = labels[i].fontSharedMaterial;
            }
        }

        void LateUpdate()
        {
            if (labels == null) return;
            bool disabled = !button.IsInteractable();
            if (disabled == shownDisabled) return;
            shownDisabled = disabled;
            for (int i = 0; i < labels.Length; i++)
                labels[i].fontSharedMaterial = disabled ? disabledLabelMaterial : labelMaterials[i];
        }

        public void OnPointerDown(PointerEventData eventData)
        {
            if (!button.IsInteractable()) return;
            held = true;
            Sink(true);
        }

        public void OnPointerUp(PointerEventData eventData)
        {
            held = false;
            Sink(false);
        }

        // Like the sprite swap: dragging off the button lifts it, dragging back on presses again.
        public void OnPointerExit(PointerEventData eventData) => Sink(false);
        public void OnPointerEnter(PointerEventData eventData)
        {
            if (held && button.IsInteractable()) Sink(true);
        }

        private void Sink(bool down)
        {
            if (down == sunk) return;
            if (down && restPositions == null) CaptureParts();
            sunk = down;
            float duration = down ? pressDuration : releaseDuration;
            Ease ease = down ? Ease.OutQuad : Ease.OutBack;

            transform.DOKill();
            transform.DOScale(down ? baseScale * pressedScale : baseScale, duration).SetEase(ease);
            if (sinkDistance <= 0f) return;
            for (int i = 0; i < parts.Length; i++)
            {
                parts[i].DOKill();
                Vector2 to = restPositions[i] + (down ? Vector2.down * sinkDistance : Vector2.zero);
                parts[i].DOAnchorPos(to, duration).SetEase(down ? Ease.OutQuad : Ease.OutCubic);
            }
        }

        private void CaptureParts()
        {
            int n = transform.childCount;
            parts = new RectTransform[n];
            restPositions = new Vector2[n];
            for (int i = 0; i < n; i++)
            {
                parts[i] = (RectTransform)transform.GetChild(i);
                restPositions[i] = parts[i].anchoredPosition;
            }
        }

        void OnDisable()
        {
            held = sunk = false;
            transform.DOKill();
            transform.localScale = baseScale;
            if (parts == null) return;
            for (int i = 0; i < parts.Length; i++)
            {
                if (parts[i] == null) continue;
                parts[i].DOKill();
                parts[i].anchoredPosition = restPositions[i];
            }
        }
    }
}

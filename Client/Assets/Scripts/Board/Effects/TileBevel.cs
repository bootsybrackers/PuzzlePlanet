using UnityEngine;

namespace PuzzleParty.Board.Effects
{
    /// <summary>
    /// The bevel over a puzzle tile (design/art/STYLE.md, "The game board"): the kit's 9-sliced
    /// tile_bevel sprite drawn just above the tile, so tiles read as blocks. It follows the tile's
    /// alpha (scramble fades) and sorting order (lifted tiles).
    /// </summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public class TileBevel : MonoBehaviour
    {
        private SpriteRenderer tile;
        private SpriteRenderer bevel;

        /// <summary>
        /// A tile_bevel sprite whose borders keep their design size on tiles that are
        /// <paramref name="localPerDesignPx"/> tile units per design px. The kit bakes at 3 texture
        /// px per design px.
        /// </summary>
        public static Sprite MakeSprite(Sprite kitBevel, float localPerDesignPx)
        {
            if (kitBevel == null || localPerDesignPx <= 0f) return null;
            float pixelsPerUnit = 3f / localPerDesignPx;
            return Sprite.Create(kitBevel.texture, kitBevel.rect, new Vector2(0.5f, 0.5f), pixelsPerUnit,
                0, SpriteMeshType.FullRect, kitBevel.border);
        }

        public static void Attach(GameObject tileObj, Sprite bevelSprite)
        {
            var tileSr = tileObj.GetComponent<SpriteRenderer>();
            if (bevelSprite == null || tileSr == null || tileSr.sprite == null) return;

            var go = new GameObject("Bevel");
            go.transform.SetParent(tileObj.transform, false);
            Bounds b = tileSr.sprite.bounds;
            go.transform.localPosition = new Vector3(b.center.x, b.center.y, 0f);

            var sr = go.AddComponent<SpriteRenderer>();
            sr.sprite = bevelSprite;
            sr.drawMode = SpriteDrawMode.Sliced;
            sr.size = new Vector2(b.size.x, b.size.y);

            var bevel = go.AddComponent<TileBevel>();
            bevel.tile = tileSr;
            bevel.bevel = sr;
            bevel.Follow();
        }

        void LateUpdate() => Follow();

        private void Follow()
        {
            if (tile == null) return;
            bevel.sortingLayerID = tile.sortingLayerID;
            bevel.sortingOrder = tile.sortingOrder + 1;
            Color c = bevel.color;
            if (!Mathf.Approximately(c.a, tile.color.a)) { c.a = tile.color.a; bevel.color = c; }
            bevel.enabled = tile.enabled;
        }
    }
}

# Run this first: python scripts/test_button.py
# This tests JUST the button + JS wiring in isolation

import gradio as gr

def test_fn(wpm, bsr):
    return f"WPM={wpm}  BSR={bsr}  ✅ Button works!"

with gr.Blocks() as app:

    gr.HTML("""
<script>
window._ms = { start: Date.now(), keys: 0, bs: 0 };
document.addEventListener("keydown", function(e) {
    window._ms.keys++;
    if (e.key === "Backspace") window._ms.bs++;
});
window.getTypingStats = function() {
    var dur = (Date.now() - window._ms.start) / 1000 || 1;
    var wpm = (window._ms.keys / 5) / (dur / 60);
    var bsr = window._ms.keys > 0 ? window._ms.bs / window._ms.keys : 0;
    return [parseFloat(wpm.toFixed(2)), parseFloat(bsr.toFixed(4))];
};
</script>
""")

    txt   = gr.Textbox(label="Type something here first")
    wpm_h = gr.Number(value=0, visible=False)
    bsr_h = gr.Number(value=0, visible=False)
    btn   = gr.Button("Test Button")
    out   = gr.Textbox(label="Result")

    btn.click(
        fn=None,
        inputs=[],
        outputs=[wpm_h, bsr_h],
        js="() => window.getTypingStats()"
    ).then(
        fn=test_fn,
        inputs=[wpm_h, bsr_h],
        outputs=[out]
    )

if __name__ == "__main__":
    print("Open http://127.0.0.1:7860")
    print("Type in the box, then click Test Button")
    print("If result shows WPM > 0, JS wiring works")
    app.launch()

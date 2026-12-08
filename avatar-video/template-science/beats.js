      // Every subtitle starts something moving. W("phrase") = when the phrase is said; B(t) snaps to the music's beat.
      // Start each scene's block with a "// scN" comment (science_anim.py --upto N cuts the beats there).
      // sc0 the hook (frame 0 is the cover: the question is already on screen with .pop0)
      draw("#h0wave", B(W("把事办成")), 1.4);
      pop("#h0num", W("把事办成") + 0.8, { scale: 1.6 });
      // sc1 rewind, then zoom in
      const z0 = W("放大"), z1 = z0 + 2.4;
      show("#z1lbl", z0, 0.3);
      { const o = { v: 1 }; tl.to(o, { v: 10000000, duration: z1 - z0 - 0.4, ease: "expo.in", onUpdate: () => {
          document.getElementById("z1n").firstChild.nodeValue = Math.round(o.v).toLocaleString("en-US"); } }, z0); }
      cam("#z1grain", z0, z1 - z0, { scale: 12, ease: "expo.in" });
      hide("#z1grain", z1 - 0.5, 0.45);
      // sc2 history (the music goes calm here)
      pop("#s2q", W("这一招"), { y: 20 }); pop("#s2who", W("发现的"), { y: 20 });
      // sc3 the ending: back to the first image
      pop("#e3a", B(W("的那一刻")), { y: 20 }); pop("#e3b", B(W("忙出来的")) - 0.6, { y: 20 });

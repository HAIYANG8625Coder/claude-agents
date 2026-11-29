      // sc0
      pop("#b1", W("忘了退订")); pop("#b2", W("每月悄悄")); pop("#b3", W("扣钱"));
      // sc2
      tl.fromTo("#x2", { opacity: 0, scale: 2.4 }, { opacity: 1, scale: 1, duration: 0.2, ease: "power4.in" }, W("聊天机器人"));
      pop("#s2a", W("研究了一下")); pop("#s2b", W("自己上网办事")); pop("#s2c", W("Meta 说它会"));
      // sc4
      pop("#s4a", W("OpenClaw")); pop("#s4b", W("开发者在玩"));
      // sc5
      pop("#s5a", W("不用装")); pop("#s5b", W("免费能开始")); show("#s5c", W("免费能开始") + 0.5);
      // sc6 architecture
      pop("#a1", W("第一层是你")); show("#a1d", W("第二层是"));
      pop("#a2", W("第二层是")); pop("#a2b", W("带浏览器"));
      pop("#a2g1", W("小 Agent")); pop("#a2g2", W("小 Agent") + 0.15); pop("#a2g3", W("小 Agent") + 0.3); show("#a2t", W("据报道"));
      pop("#a2p", W("你关了 app")); tl.fromTo("#a2pb", { scaleX: 0.05 }, { scaleX: 1, duration: 1.4, ease: "none" }, W("你关了 app") + 0.2);
      show("#a2d", W("第三层是")); pop("#a3", W("第三层是"));
      pop("#a3a", W("都得它点头")); pop("#a3b", W("密码和付款方式")); pop("#a3c", W("自己看不到"));
      // sc7 sequence
      sq("#q1", "帮我找出"); sq("#q2", "先给它邮箱权限"); sq("#q3", "翻邮箱里的收据"); sq("#q4", "把订阅列出来");
      sq("#q5", "你选好"); sq("#q6", "去网站上退订"); pop("#qq", W("退订算不算")); sq("#q7", "算的话"); sq("#q8", "你点了允许");
      pop("#qlog", W("每一步都记在"));
      // sc8 – sc13
      pop("#s8a", W("漏掉过"));
      pop("#s9a", W("一度"));
      pop("#s10a", W("十月底") + 0.6); show("#s10b", W("十月底") + 1.2);
      pop("#n1", W("亚马逊")); pop("#n2", W("路透还报道"));
      tl.fromTo("#n3", { opacity: 0, scale: 2.2 }, { opacity: 1, scale: 1, duration: 0.2, ease: "power4.in" }, W("这是 AI 幻觉"));
      pop("#s12a", W("邮箱先给只读")); pop("#s12b", W("付款自己点确认"));

# Economy
Count whole ore and coins. Tune production, storage, prices and time limits in a Godot Resource. Compare queues before tuning. Check time to hire, time to first upgrade and offline returns.
In data/mine.tres arrays follow crew, pick, cart, lift, mill. Prices double per rank. Each tick first drains the lift queue through the mill, then feeds the lift and cart, then adds worker output. Hire enables automatic selling. Ten stone pay for one hire. 18 further ticks fund a pick upgrade. These are starting balance assumptions.

The eight depth arrays in data/mine.tres share one index. Unlock by meeting the current refined quota and paying the next permit. Crew rarity advances through shared XP, not random hiring. Configure streaks, research and collection milestones in data/career.tres. Relics are guaranteed at thresholds for this build. Validate pacing on devices before release.

style_prices in data/mine.tres sets one-time prices for Pine, Ember, Indigo and Brass. Switching owned finishes is free. Finishes have no production effects. Save v4 stores owned bits and the equipped index locally. No account or real-money transactions.


## Floor operations

Eight floors each have 27 ranks across crew, tools, carts, hoists, processing and a specialty. Track prices, increments, depth factors and caps live in data/mine.tres. Permanent staff produce on inactive floors with standby transport and processing. Five delivery goals per floor reward refining. Survey misses show Manhattan distance. Three attempts per survey, with 30 refined units to recharge. Each floor has one museum find.

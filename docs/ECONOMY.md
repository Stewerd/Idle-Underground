# Economy
Count whole ore and coins. Tune production, storage, prices and time limits in a Godot Resource. Compare queues before tuning. Check time to hire, time to first upgrade and offline returns.
In data/mine.tres arrays follow crew, pick, cart, lift, mill. Prices double per rank. Each tick first drains the lift queue through the mill, then feeds the lift and cart, then adds worker output. Hire enables automatic selling. Ten stone pay for one hire. 18 further ticks fund a pick upgrade. These are starting balance assumptions.

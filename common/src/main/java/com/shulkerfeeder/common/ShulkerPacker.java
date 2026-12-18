package com.shulkerfeeder.common;

import java.util.List;
import java.util.Objects;

/**
 * Packs an incoming item stack into Shulker Box items stored in chest slots.
 *
 * <p>The chest slots are scanned in ascending slot order. Each eligible
 * Shulker Box is filled in its own internal slot order before moving on to the
 * next Shulker Box. The incoming stack itself is never mutated; the caller is
 * responsible for handling the returned inserted amount according to the
 * vanilla transfer contract for the target Minecraft version.</p>
 */
public final class ShulkerPacker {
    private ShulkerPacker() {
    }

    /**
     * Attempts to insert the incoming stack into Shulker Box items found in
     * {@code chestSlots}.
     *
     * @param ops        version-specific stack operations
     * @param chestSlots mutable list of the chest's slots in ascending slot order
     * @param incoming   the stack being inserted; not mutated by this method
     * @param <S>        item stack type
     * @return the number of items inserted into Shulker Boxes
     */
    public static <S> int insert(ShulkerOps<S> ops, List<S> chestSlots, S incoming) {
        Objects.requireNonNull(ops, "ops");
        Objects.requireNonNull(chestSlots, "chestSlots");
        Objects.requireNonNull(incoming, "incoming");

        if (ops.isEmpty(incoming)) {
            return 0;
        }
        // A Shulker Box must never be stored inside another Shulker Box.
        if (ops.isShulkerBoxItem(incoming)) {
            return 0;
        }

        int total = ops.getCount(incoming);
        int remaining = total;

        for (int chestSlot = 0; chestSlot < chestSlots.size() && remaining > 0; chestSlot++) {
            S shulkerBox = chestSlots.get(chestSlot);
            if (shulkerBox == null || ops.isEmpty(shulkerBox) || !ops.isShulkerBoxItem(shulkerBox)) {
                continue;
            }

            List<S> contents = ops.readContents(shulkerBox);
            int remainingBefore = remaining;

            for (int slot = 0; slot < contents.size() && remaining > 0; slot++) {
                S existing = contents.get(slot);

                if (existing == null || ops.isEmpty(existing)) {
                    int maxCount = ops.getMaxCount(incoming);
                    if (maxCount <= 0) {
                        continue;
                    }
                    int amount = Math.min(remaining, maxCount);
                    contents.set(slot, ops.copyWithCount(incoming, amount));
                    remaining -= amount;
                } else if (ops.isSameItemAndData(existing, incoming)) {
                    int maxCount = ops.getMaxCount(existing);
                    int space = maxCount - ops.getCount(existing);
                    if (space <= 0) {
                        continue;
                    }
                    int amount = Math.min(remaining, space);
                    int newCount = ops.getCount(existing) + amount;
                    contents.set(slot, ops.copyWithCount(existing, newCount));
                    remaining -= amount;
                }
            }

            if (remaining != remainingBefore) {
                ops.writeContents(shulkerBox, contents);
                // Write the stack reference back so inventory implementations that
                // replace stacks on set still observe the updated item data.
                chestSlots.set(chestSlot, shulkerBox);
            }
        }

        return total - remaining;
    }
}

package com.shulkerfeeder.v1_21_11;

import com.shulkerfeeder.common.ShulkerPacker;
import com.shulkerfeeder.v1_21_11.mixin.CompoundContainerAccessor;
import java.util.AbstractList;
import java.util.List;
import net.minecraft.world.CompoundContainer;
import net.minecraft.world.Container;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.entity.ChestBlockEntity;
import net.minecraft.world.level.block.entity.TrappedChestBlockEntity;

/** Connects vanilla chest containers to the version-independent packing rules. */
public final class ShulkerChestHelper {
    private ShulkerChestHelper() {
    }

    /**
     * Accepts single chests and double chests made from ordinary chest block
     * entities. Trapped chests and unrelated containers are intentionally
     * rejected.
     */
    public static boolean isOrdinaryChest(Container container) {
        if (container instanceof TrappedChestBlockEntity) {
            return false;
        }
        if (container instanceof ChestBlockEntity) {
            return true;
        }
        if (container instanceof CompoundContainer compound) {
            CompoundContainerAccessor accessor = (CompoundContainerAccessor) compound;
            return isOrdinaryChestPart(accessor.shulkerfeeder$getContainer1())
                    && isOrdinaryChestPart(accessor.shulkerfeeder$getContainer2());
        }
        return false;
    }

    private static boolean isOrdinaryChestPart(Container container) {
        return container instanceof ChestBlockEntity && !(container instanceof TrappedChestBlockEntity);
    }

    /** Returns whether any Shulker Box item in the chest can accept at least one item. */
    public static boolean hasShulkerBoxWithSpace(Container chest) {
        for (int slot = 0; slot < chest.getContainerSize(); slot++) {
            ItemStack stack = chest.getItem(slot);
            if (!ComponentShulkerOps.INSTANCE.isShulkerBoxItem(stack)) {
                continue;
            }
            List<ItemStack> contents = ComponentShulkerOps.INSTANCE.readContents(stack);
            for (ItemStack stored : contents) {
                if (stored.isEmpty() || stored.getCount() < stored.getMaxStackSize()) {
                    return true;
                }
            }
        }
        return false;
    }

    /** Packs the incoming stack into Shulker Box items in the chest and returns the inserted amount. */
    public static int packIntoShulkerBoxes(Container chest, ItemStack incoming) {
        List<ItemStack> slots = new AbstractList<>() {
            @Override
            public ItemStack get(int index) {
                return chest.getItem(index);
            }

            @Override
            public ItemStack set(int index, ItemStack element) {
                ItemStack previous = chest.getItem(index);
                chest.setItem(index, element);
                return previous;
            }

            @Override
            public int size() {
                return chest.getContainerSize();
            }
        };

        int inserted = ShulkerPacker.insert(ComponentShulkerOps.INSTANCE, slots, incoming);
        if (inserted > 0) {
            chest.setChanged();
        }
        return inserted;
    }
}

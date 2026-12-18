package com.shulkerfeeder.v1_20_1;

import com.shulkerfeeder.common.ShulkerOps;
import java.util.List;
import net.minecraft.core.NonNullList;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.ShulkerBoxBlock;
import net.minecraft.world.level.block.entity.BlockEntityType;

/**
 * Shulker Box storage adapter for Minecraft versions that store container
 * contents in the BlockEntityTag NBT compound of the Shulker Box item.
 */
public final class LegacyNbtShulkerOps implements ShulkerOps<ItemStack> {
    public static final LegacyNbtShulkerOps INSTANCE = new LegacyNbtShulkerOps();
    private static final int SHULKER_SLOTS = 27;

    private LegacyNbtShulkerOps() {
    }

    @Override
    public boolean isEmpty(ItemStack stack) {
        return stack.isEmpty();
    }

    @Override
    public int getCount(ItemStack stack) {
        return stack.getCount();
    }

    @Override
    public int getMaxCount(ItemStack stack) {
        return stack.getMaxStackSize();
    }

    @Override
    public boolean isShulkerBoxItem(ItemStack stack) {
        return !stack.isEmpty()
                && stack.getItem() instanceof BlockItem blockItem
                && blockItem.getBlock() instanceof ShulkerBoxBlock;
    }

    @Override
    public boolean isSameItemAndData(ItemStack first, ItemStack second) {
        return ItemStack.isSameItemSameTags(first, second);
    }

    @Override
    public ItemStack copyWithCount(ItemStack stack, int count) {
        return stack.copyWithCount(count);
    }

    @Override
    public List<ItemStack> readContents(ItemStack shulkerBox) {
        NonNullList<ItemStack> contents = NonNullList.withSize(SHULKER_SLOTS, ItemStack.EMPTY);
        CompoundTag blockEntityTag = BlockItem.getBlockEntityData(shulkerBox);
        if (blockEntityTag != null) {
            ContainerHelper.loadAllItems(blockEntityTag, contents);
        }
        return contents;
    }

    @Override
    public void writeContents(ItemStack shulkerBox, List<ItemStack> contents) {
        CompoundTag existing = BlockItem.getBlockEntityData(shulkerBox);
        CompoundTag blockEntityTag = existing == null ? new CompoundTag() : existing.copy();
        NonNullList<ItemStack> items = NonNullList.withSize(SHULKER_SLOTS, ItemStack.EMPTY);
        for (int slot = 0; slot < SHULKER_SLOTS && slot < contents.size(); slot++) {
            items.set(slot, contents.get(slot));
        }
        ContainerHelper.saveAllItems(blockEntityTag, items);
        BlockItem.setBlockEntityData(shulkerBox, BlockEntityType.SHULKER_BOX, blockEntityTag);
    }
}

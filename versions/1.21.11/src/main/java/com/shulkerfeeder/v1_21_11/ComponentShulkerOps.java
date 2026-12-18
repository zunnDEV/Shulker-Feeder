package com.shulkerfeeder.v1_21_11;

import com.shulkerfeeder.common.ShulkerOps;
import java.util.List;
import net.minecraft.core.NonNullList;
import net.minecraft.core.component.DataComponents;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.ItemContainerContents;
import net.minecraft.world.level.block.ShulkerBoxBlock;

/**
 * Shulker Box storage adapter for Minecraft versions that store container
 * contents in the item CONTAINER component.
 */
public final class ComponentShulkerOps implements ShulkerOps<ItemStack> {
    public static final ComponentShulkerOps INSTANCE = new ComponentShulkerOps();
    private static final int SHULKER_SLOTS = 27;

    private ComponentShulkerOps() {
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
        return ItemStack.isSameItemSameComponents(first, second);
    }

    @Override
    public ItemStack copyWithCount(ItemStack stack, int count) {
        return stack.copyWithCount(count);
    }

    @Override
    public List<ItemStack> readContents(ItemStack shulkerBox) {
        NonNullList<ItemStack> contents = NonNullList.withSize(SHULKER_SLOTS, ItemStack.EMPTY);
        ItemContainerContents container = shulkerBox.get(DataComponents.CONTAINER);
        if (container != null) {
            container.copyInto(contents);
        }
        return contents;
    }

    @Override
    public void writeContents(ItemStack shulkerBox, List<ItemStack> contents) {
        shulkerBox.set(DataComponents.CONTAINER, ItemContainerContents.fromItems(contents));
    }
}

package com.shulkerfeeder.common;

import java.util.List;

/**
 * Version-specific view of item stacks and Shulker Box storage.
 *
 * <p>Implementations adapt Minecraft's item stack representation for one
 * Minecraft version. The packing rules themselves stay in {@link ShulkerPacker}
 * and do not depend on any Minecraft class.</p>
 *
 * @param <S> the item stack type used by the implementation
 */
public interface ShulkerOps<S> {
    /** Returns whether the stack is empty. */
    boolean isEmpty(S stack);

    /** Returns the number of items in the stack. */
    int getCount(S stack);

    /** Returns the largest legal stack size for the item in the stack. */
    int getMaxCount(S stack);

    /** Returns whether the stack is a Shulker Box item. */
    boolean isShulkerBoxItem(S stack);

    /** Returns whether two non-empty stacks have the same item and the same item data. */
    boolean isSameItemAndData(S first, S second);

    /** Returns a copy of the stack with the given count. The source stack is not changed. */
    S copyWithCount(S stack, int count);

    /**
     * Reads the Shulker Box contents as a mutable list of 27 slots. Missing
     * container data is returned as 27 empty stacks. The returned list belongs
     * to the caller until it is passed back to {@link #writeContents}.
     */
    List<S> readContents(S shulkerBox);

    /**
     * Writes the given 27-slot content list back to the Shulker Box item stack
     * in place. Other item data on the stack must be preserved.
     */
    void writeContents(S shulkerBox, List<S> contents);
}

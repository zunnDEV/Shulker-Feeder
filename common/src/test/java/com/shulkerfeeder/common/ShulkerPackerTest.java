package com.shulkerfeeder.common;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotSame;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Objects;
import org.junit.jupiter.api.Test;

class ShulkerPackerTest {

    /** Minimal mutable stack model for exercising the version-independent rules. */
    private static final class FakeStack {
        final String item;
        int count;
        String data;
        boolean shulker;
        final List<FakeStack> contents;

        FakeStack(String item, int count, String data, boolean shulker, List<FakeStack> contents) {
            this.item = item;
            this.count = count;
            this.data = data;
            this.shulker = shulker;
            this.contents = contents;
        }

        static FakeStack normal(String item, int count) {
            return new FakeStack(item, count, "", false, null);
        }

        static FakeStack shulker() {
            List<FakeStack> slots = new ArrayList<>();
            for (int i = 0; i < 27; i++) {
                slots.add(null);
            }
            return new FakeStack("shulker_box", 1, "", true, slots);
        }

        FakeStack copyWithCount(int newCount) {
            List<FakeStack> copiedContents = null;
            if (contents != null) {
                copiedContents = new ArrayList<>(contents);
            }
            return new FakeStack(item, newCount, data, shulker, copiedContents);
        }

        @Override
        public String toString() {
            return count + "x" + item + (data.isEmpty() ? "" : "(" + data + ")");
        }
    }

    private static final class FakeOps implements ShulkerOps<FakeStack> {
        @Override
        public boolean isEmpty(FakeStack stack) {
            return stack == null || stack.count <= 0;
        }

        @Override
        public int getCount(FakeStack stack) {
            return stack.count;
        }

        @Override
        public int getMaxCount(FakeStack stack) {
            if (stack.item.equals("sword") || stack.item.equals("shulker_box")) {
                return 1;
            }
            if (stack.item.equals("ender_pearl")) {
                return 16;
            }
            return 64;
        }

        @Override
        public boolean isShulkerBoxItem(FakeStack stack) {
            return stack.shulker;
        }

        @Override
        public boolean isSameItemAndData(FakeStack first, FakeStack second) {
            return first.item.equals(second.item) && Objects.equals(first.data, second.data);
        }

        @Override
        public FakeStack copyWithCount(FakeStack stack, int count) {
            return stack.copyWithCount(count);
        }

        @Override
        public List<FakeStack> readContents(FakeStack shulkerBox) {
            return new ArrayList<>(shulkerBox.contents);
        }

        @Override
        public void writeContents(FakeStack shulkerBox, List<FakeStack> contents) {
            shulkerBox.contents.clear();
            shulkerBox.contents.addAll(contents);
        }
    }

    private static List<FakeStack> slots(FakeStack... entries) {
        return new ArrayList<>(Arrays.asList(entries));
    }

    private final FakeOps ops = new FakeOps();

    @Test
    void insertsIntoEmptyShulkerBox() {
        List<FakeStack> chest = slots(FakeStack.shulker(), null);
        FakeStack incoming = FakeStack.normal("stone", 32);

        int inserted = ShulkerPacker.insert(ops, chest, incoming);

        assertEquals(32, inserted);
        assertEquals(32, chest.get(0).contents.get(0).count);
        assertEquals("stone", chest.get(0).contents.get(0).item);
        assertEquals(32, incoming.count, "incoming stack must not be mutated");
        assertTrue(chest.get(1) == null);
    }

    @Test
    void fillsFirstShulkerBeforeSecond() {
        FakeStack first = FakeStack.shulker();
        FakeStack second = FakeStack.shulker();
        List<FakeStack> chest = slots(first, second);

        int inserted = ShulkerPacker.insert(ops, chest, FakeStack.normal("dirt", 64));

        assertEquals(64, inserted);
        assertEquals(64, first.contents.get(0).count);
        assertTrue(second.contents.stream().allMatch(Objects::isNull));
    }

    @Test
    void movesToNextShulkerWhenFirstIsFull() {
        FakeStack first = FakeStack.shulker();
        for (int i = 0; i < 27; i++) {
            first.contents.set(i, FakeStack.normal("stone", 64));
        }
        FakeStack second = FakeStack.shulker();
        List<FakeStack> chest = slots(first, second);

        int inserted = ShulkerPacker.insert(ops, chest, FakeStack.normal("stone", 10));

        assertEquals(10, inserted);
        assertEquals(64, first.contents.get(0).count);
        assertEquals(10, second.contents.get(0).count);
    }

    @Test
    void mergesIntoMatchingStackAndUsesFreeSlots() {
        FakeStack shulker = FakeStack.shulker();
        shulker.contents.set(0, FakeStack.normal("cobblestone", 60));
        List<FakeStack> chest = slots(shulker);

        int inserted = ShulkerPacker.insert(ops, chest, FakeStack.normal("cobblestone", 10));

        assertEquals(10, inserted);
        assertEquals(64, shulker.contents.get(0).count);
        assertEquals(6, shulker.contents.get(1).count);
    }

    @Test
    void doesNotMergeDifferentItemData() {
        FakeStack shulker = FakeStack.shulker();
        FakeStack named = FakeStack.normal("stone", 10);
        named.data = "name=special";
        shulker.contents.set(0, named);
        List<FakeStack> chest = slots(shulker);

        int inserted = ShulkerPacker.insert(ops, chest, FakeStack.normal("stone", 5));

        assertEquals(5, inserted);
        assertEquals(10, shulker.contents.get(0).count);
        assertEquals(5, shulker.contents.get(1).count);
        assertEquals("name=special", shulker.contents.get(0).data);
    }

    @Test
    void returnsOnlyAmountThatFits() {
        FakeStack shulker = FakeStack.shulker();
        for (int i = 0; i < 27; i++) {
            shulker.contents.set(i, FakeStack.normal("stone", 64));
        }
        List<FakeStack> chest = slots(shulker, null);

        int inserted = ShulkerPacker.insert(ops, chest, FakeStack.normal("stone", 12));

        assertEquals(0, inserted);
        assertTrue(chest.get(1) == null, "packer must not use normal chest slots");
    }

    @Test
    void returnsOnlyTheAmountThatFitsAndLeavesSourceUnchanged() {
        FakeStack shulker = FakeStack.shulker();
        for (int i = 0; i < 27; i++) {
            shulker.contents.set(i, FakeStack.normal("stone", 64));
        }
        shulker.contents.set(5, FakeStack.normal("stone", 63));
        List<FakeStack> chest = slots(shulker);
        FakeStack incoming = FakeStack.normal("stone", 5);

        int inserted = ShulkerPacker.insert(ops, chest, incoming);

        assertEquals(1, inserted);
        assertEquals(64, shulker.contents.get(5).count);
        assertEquals(5, incoming.count);
    }

    @Test
    void spreadsAcrossShulkersWhenNeeded() {
        FakeStack first = FakeStack.shulker();
        for (int i = 0; i < 26; i++) {
            first.contents.set(i, FakeStack.normal("stone", 64));
        }
        first.contents.set(26, FakeStack.normal("stone", 60));
        FakeStack second = FakeStack.shulker();
        List<FakeStack> chest = slots(first, second);

        int inserted = ShulkerPacker.insert(ops, chest, FakeStack.normal("stone", 10));

        assertEquals(10, inserted);
        assertEquals(64, first.contents.get(26).count);
        assertEquals(6, second.contents.get(0).count);
    }

    @Test
    void rejectsShulkerBoxAsIncomingItem() {
        FakeStack target = FakeStack.shulker();
        List<FakeStack> chest = new ArrayList<>(List.of(target));

        int inserted = ShulkerPacker.insert(ops, chest, FakeStack.shulker());

        assertEquals(0, inserted);
        assertTrue(target.contents.stream().allMatch(Objects::isNull));
    }

    @Test
    void respectsSmallerMaxStackSize() {
        FakeStack shulker = FakeStack.shulker();
        shulker.contents.set(0, FakeStack.normal("ender_pearl", 10));
        List<FakeStack> chest = slots(shulker);

        int inserted = ShulkerPacker.insert(ops, chest, FakeStack.normal("ender_pearl", 10));

        assertEquals(10, inserted);
        assertEquals(16, shulker.contents.get(0).count);
        assertEquals(4, shulker.contents.get(1).count);
    }

    @Test
    void skipsNonShulkerSlots() {
        List<FakeStack> chest = slots(FakeStack.normal("dirt", 64), null, FakeStack.shulker());

        int inserted = ShulkerPacker.insert(ops, chest, FakeStack.normal("stone", 3));

        assertEquals(3, inserted);
        assertEquals(3, chest.get(2).contents.get(0).count);
    }

    @Test
    void writeBackKeepsSameShulkerObjectReference() {
        FakeStack shulker = FakeStack.shulker();
        List<FakeStack> chest = slots(shulker);

        ShulkerPacker.insert(ops, chest, FakeStack.normal("stone", 1));

        assertTrue(chest.get(0) == shulker);
        assertNotSame(FakeStack.normal("stone", 1), chest.get(0));
    }
}
